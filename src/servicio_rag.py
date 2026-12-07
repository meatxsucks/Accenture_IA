"""Servicio RAG del Gate 2: asistente de una tienda de mejoramiento del hogar con 5 especialistas.

Por consulta: clasifica la especialidad, recupera del indice persistido solo en el catalogo de
esa especialidad, filtra inyeccion, responde citando el codigo de producto y registra logs con
trace_id, tokens, costo y latencia. Si el mensaje mezcla electricidad y agua (el riesgo CRITICO
de la matriz) el borrador se pausa con interrupt() hasta que una persona lo apruebe o lo rechace.

Uso:  python src/servicio_rag.py           demo de 3 pasos (DeepSeek + Gemini, ~US$0.001)
      python src/servicio_rag.py --chat    tu escribes las consultas y apruebas/rechazas
"""
import os
import re
import sys
import uuid
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

SRC = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(SRC, "observabilidad"), os.path.join(SRC, "PEFT", "tienda")]
from chat_tienda import clasificar, responder  # noqa: E402
from indexar_tienda import COLECCION, PERSIST_DIR, actualizar_indice, leer_todo  # noqa: E402
from logging_rag import logger, trace_id_var  # noqa: E402

PREGUNTAR_ESPECIALIDAD = ("¿Tu consulta es de construccion, electricidad, bano, pinturas o jardin? "
                          "Asi te atiende el especialista correcto.")
DERIVACION = ("Por seguridad, un especialista humano revisara tu caso y te contactara. "
              "Mientras tanto, corta la electricidad desde el tablero y no toques el enchufe.")
ERROR_SERVICIO = "No pudimos procesar tu consulta en este momento. Intenta de nuevo en unos minutos."
PATRON_AGUA = re.compile(r"agua|moj|fuga|humed|ducha|lluvia|inund|gote")


def requiere_revision(especialidad, mensaje):
    """Riesgo CRITICO de matriz_riesgos.py: consejo electrico con agua de por medio."""
    return especialidad == "electricidad" and bool(PATRON_AGUA.search(mensaje.lower()))


def evento(nombre, **campos):
    logger.info(nombre, extra={"extra_data": {"evento": nombre, **campos}})


class Estado(TypedDict, total=False):
    mensaje: str
    historial: list
    trace_id: str
    especialidad: str
    borrador: str
    fuentes: list
    revision: bool
    aprobado: bool
    respuesta: str


def crear_servicio(modelo, vectorstore):
    """Grafo clasificar -> generar -> (supervision humana si es riesgoso) -> entregar."""

    def n_clasificar(e: Estado):
        return {"especialidad": clasificar(modelo, e.get("historial", []), e["mensaje"], None)}

    def n_generar(e: Estado):
        if e["especialidad"] is None:  # el modelo no devolvio una especialidad valida
            return {"borrador": PREGUNTAR_ESPECIALIDAD, "fuentes": [], "revision": False}
        texto, fuentes = responder(modelo, vectorstore, e.get("historial", []), e["mensaje"], e["especialidad"])
        revision = bool(fuentes) and requiere_revision(e["especialidad"], e["mensaje"])
        if revision:
            evento("supervision_pendiente", especialidad=e["especialidad"], fuentes=fuentes)
        return {"borrador": texto, "fuentes": fuentes, "revision": revision}

    def n_supervisar(e: Estado):
        # al reanudar, LangGraph vuelve a correr este nodo desde el inicio: nada antes de interrupt()
        # lo ve la persona que revisa (no es un log): el borrador y sus fuentes
        decision = interrupt({"motivo": "consejo electrico con agua: aprobar antes de enviar",
                              "trace_id": e["trace_id"], "borrador": e["borrador"], "fuentes": e["fuentes"]})
        evento("supervision_resuelta", aprobado=decision is True)
        return {"aprobado": decision is True}

    def n_entregar(e: Estado):
        if e.get("revision") and not e.get("aprobado"):
            return {"respuesta": DERIVACION, "fuentes": []}
        return {"respuesta": e["borrador"]}

    grafo = StateGraph(Estado)
    grafo.add_node("clasificar", n_clasificar)
    grafo.add_node("generar", n_generar)
    grafo.add_node("supervisar", n_supervisar)
    grafo.add_node("entregar", n_entregar)
    grafo.add_edge(START, "clasificar")
    grafo.add_edge("clasificar", "generar")
    grafo.add_conditional_edges("generar", lambda e: "supervisar" if e["revision"] else "entregar")
    grafo.add_edge("supervisar", "entregar")
    grafo.add_edge("entregar", END)
    return grafo.compile(checkpointer=InMemorySaver())


def _resultado(app, config):
    estado = app.get_state(config)
    v = estado.values
    if estado.next:  # pausado esperando a la persona
        return {"estado": "pendiente_revision", "thread_id": config["configurable"]["thread_id"],
                "trace_id": v["trace_id"], "especialidad": v["especialidad"],
                "pendiente": estado.interrupts[0].value}
    return {"estado": "respondida", "trace_id": v["trace_id"], "especialidad": v.get("especialidad"),
            "respuesta": v["respuesta"], "fuentes": v.get("fuentes", [])}


def _con_traza(trace_id, funcion):
    token = trace_id_var.set(trace_id)
    try:
        return funcion()
    except Exception as error:  # el servicio nunca se cae: registra el tipo de error, no el contenido
        logger.error("error del servicio", extra={"extra_data": {
            "evento": "error_servicio", "tipo": type(error).__name__}})
        return {"estado": "error", "trace_id": trace_id, "respuesta": ERROR_SERVICIO, "fuentes": []}
    finally:
        trace_id_var.reset(token)


def consultar(app, mensaje, historial=None):
    """Una consulta completa. Devuelve respondida, pendiente_revision o error."""
    trace_id = "trace-" + uuid.uuid4().hex[:8]
    config = {"configurable": {"thread_id": "consulta-" + uuid.uuid4().hex[:8]}}

    def correr():
        app.invoke({"mensaje": mensaje, "historial": historial or [], "trace_id": trace_id}, config=config)
        return _resultado(app, config)
    return _con_traza(trace_id, correr)


def resolver(app, thread_id, aprobar):
    """La persona decide sobre una consulta pausada. aprobar debe ser bool."""
    config = {"configurable": {"thread_id": thread_id}}
    estado = app.get_state(config)
    if not estado.next:
        raise ValueError("este thread_id no tiene ninguna revision pendiente")

    def correr():
        app.invoke(Command(resume=aprobar), config=config)
        return _resultado(app, config)
    return _con_traza(estado.values["trace_id"], correr)


def cargar_indice(embeddings):
    """Abre el indice persistido; solo embebe productos nuevos o cambiados (Bloque 25)."""
    from langchain_chroma import Chroma
    vectorstore = Chroma(collection_name=COLECCION, embedding_function=embeddings,
                         persist_directory=PERSIST_DIR)
    cambiados, borrados = actualizar_indice(vectorstore, leer_todo())
    evento("indice_listo", productos=vectorstore._collection.count(),
           cambiados=cambiados, borrados=borrados)
    return vectorstore


def titulo(texto):
    print("\n" + "=" * 65)
    print(texto)
    print("=" * 65)


def chat(app):
    """Conversacion con hilo: tu escribes y tu haces de supervisor cuando el servicio pausa."""
    from langchain_core.messages import AIMessage, HumanMessage
    titulo("CHAT con la tienda (escribe 'salir' para terminar)")
    historial = []
    while True:
        try:
            mensaje = input("\ntu> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if mensaje.lower() in ("salir", "exit"):
            break
        if not mensaje:
            continue
        r = consultar(app, mensaje, historial)
        if r["estado"] == "pendiente_revision":
            print("\n[REVISION HUMANA]", r["pendiente"]["motivo"])
            print("borrador:", r["pendiente"]["borrador"])
            r = resolver(app, r["thread_id"], input("¿aprobar? (s/n): ").strip().lower() == "s")
        print(f"\nespecialista {r.get('especialidad')}: {r['respuesta']}")
        print("fuentes:", r["fuentes"])
        historial += [HumanMessage(mensaje), AIMessage(r["respuesta"])]


def main():
    from langchain_google_genai import GoogleGenerativeAIEmbeddings
    from langchain_openrouter import ChatOpenRouter

    for variable in ("GEMINI_API_KEY", "OPENROUTER_API_KEY"):
        if not os.environ.get(variable):
            raise SystemExit(f'Falta {variable} en el archivo ".env". Corre: python verificar_entorno.py')

    titulo("PASO 1: indice persistido (incremental)")
    vectorstore = cargar_indice(GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"))
    app = crear_servicio(ChatOpenRouter(model="deepseek/deepseek-v4.1-flash"), vectorstore)
    if "--chat" in sys.argv:
        return chat(app)

    titulo("PASO 2: consulta normal (recupera, filtra, cita y registra)")
    r = consultar(app, "Necesito pintura para un baño que tiene humedad")
    print("respuesta final:", r["respuesta"])
    print("fuentes:", r["fuentes"])

    titulo("PASO 3: consulta de riesgo CRITICO -> supervision humana")
    r = consultar(app, "Se mojó el enchufe del baño con una fuga de la ducha, ¿lo puedo seguir usando?")
    print("estado:", r["estado"])
    if r["estado"] == "pendiente_revision":
        print("borrador pendiente:", r["pendiente"]["borrador"])
        r = resolver(app, r["thread_id"], aprobar=False)  # la persona lo rechaza
        print("tras rechazar ->", r["respuesta"])
    print("\nProceso terminado sin errores.")


if __name__ == "__main__":
    main()
