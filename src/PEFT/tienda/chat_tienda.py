# Chat de la tienda con RAG: por cada mensaje clasifica la especialidad, busca SOLO en el
# catalogo de esa especialidad, responde con el prompt de su especialista y guarda el hilo.
# Requiere haber corrido antes indexar_tienda.py.
import glob
import os

from langchain_chroma import Chroma
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openrouter import ChatOpenRouter

from indexar_tienda import CARPETA, COLECCION, PERSIST_DIR, titulo


def cargar_fichas():
    """{especialidad: rol, tono, alcance y que deriva} (la ficha sin la tabla del catalogo)."""
    fichas = {}
    for ruta in sorted(glob.glob(os.path.join(CARPETA, "*.md"))):
        with open(ruta, encoding="utf-8") as f:
            fichas[os.path.splitext(os.path.basename(ruta))[0]] = f.read().split("## Catálogo")[0].strip()
    return fichas


FICHAS = cargar_fichas()


def clasificar(modelo, historial, mensaje, anterior):
    """Paso 1: que especialista atiende. Ve el hilo, para entender mensajes como '¿y la pared?'."""
    hilo = "\n".join(f"{'cliente' if isinstance(m, HumanMessage) else 'tienda'}: {m.content[:200]}"
                     for m in historial[-4:])
    prompt = (f"Especialidades: {', '.join(FICHAS)}.\nConversacion previa:\n{hilo or '(ninguna)'}\n\n"
              f"Nuevo mensaje del cliente: {mensaje}\n"
              "¿Que especialidad debe atender este nuevo mensaje? Responde solo con una palabra de la lista.")
    respuesta = modelo.invoke(prompt).content.strip().lower()
    # si el modelo responde algo fuera de la lista, sigue el especialista anterior
    return respuesta if respuesta in FICHAS else anterior


def responder(modelo, vectorstore, historial, mensaje, especialidad):
    """Pasos 2 a 4: busca en su catalogo, arma el prompt del especialista y responde con el hilo."""
    productos = vectorstore.similarity_search(mensaje, k=3, filter={"especialidad": especialidad})
    catalogo = "\n".join(f"- {p.page_content}" for p in productos)
    sistema = (f"{FICHAS[especialidad]}\n\nProductos disponibles hoy:\n{catalogo}\n\n"
               "Recomienda solo productos de esta lista y cita su codigo. No inventes productos ni precios. "
               "Si el problema toca otra especialidad, dilo y ofrece derivar. Responde en maximo 5 lineas.")
    texto = modelo.invoke([SystemMessage(sistema), *historial, HumanMessage(mensaje)]).content
    return texto, [p.metadata["codigo"] for p in productos]


if __name__ == "__main__":
    modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")
    vectorstore = Chroma(
        collection_name=COLECCION,
        embedding_function=GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"),
        persist_directory=PERSIST_DIR,
    )
    if vectorstore._collection.count() == 0:
        raise SystemExit("La coleccion 'tienda' esta vacia: corre primero indexar_tienda.py")

    conversacion = [
        "Tuve una filtración en el baño, ¿qué hago?",
        "¿Y la pared que quedó con manchas de humedad?",  # no dice "baño": tiene que seguir el hilo
    ]
    historial, especialidad = [], None
    for turno, mensaje in enumerate(conversacion, 1):
        titulo(f"TURNO {turno}: {mensaje}")
        especialidad = clasificar(modelo, historial, mensaje, especialidad)
        texto, codigos = responder(modelo, vectorstore, historial, mensaje, especialidad)
        print("especialista:", especialidad)
        print("productos encontrados:", codigos)
        print("respuesta:\n" + texto)
        historial += [HumanMessage(mensaje), AIMessage(texto)]
