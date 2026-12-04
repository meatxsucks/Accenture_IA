# --- Imports ---
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openrouter import ChatOpenRouter
from langchain_classic.agents import (
    AgentExecutor,
    create_tool_calling_agent,
)

from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
)
from langchain_core.chat_history import (
    InMemoryChatMessageHistory,
)
from langchain_core.runnables.history import (
    RunnableWithMessageHistory,
)
import json
from datetime import datetime, timezone

from herramientas import (
    calcular_costo_envio,
    consultar_estado_envio_detallado,
    generar_reembolso,
    reagendar_envio,
    registro_aprobaciones,
)

# --- Trazas del agente (JSONL) ---
def registrar_traza(
    session_id: str,
    entrada: str,
    resultado: dict,
) -> None:
    """Guarda una interacción del agente como una
    línea JSON en trazas_agente.jsonl: qué se
    preguntó, qué herramientas se usaron y con qué
    argumentos, y la respuesta final. Si "resultado"
    no trae "intermediate_steps" (por ejemplo, con
    return_intermediate_steps=False), acciones queda
    como una lista vacía en vez de fallar."""

    registro = {
        "timestamp": datetime.now(timezone.utc)
            .isoformat(),
        "session_id": session_id,
        "entrada": entrada,
        "acciones": [
            {
                "herramienta": accion.tool,
                "argumentos": accion.tool_input,
                "observacion": observacion,
            }
            for accion, observacion in resultado.get(
                "intermediate_steps", [])
        ],
        "respuesta_final": resultado["output"]
    }

    with open(
        "trazas_agente.jsonl", "a", encoding="utf-8"
    ) as archivo:
        archivo.write(
            json.dumps(registro, ensure_ascii=False)
            + "\n"
        )

def marcar_repeticiones_sospechosas(
    archivo: str = "trazas_agente.jsonl",
) -> None:
    """Recorre un archivo de trazas y marca las
    sesiones donde la misma herramienta se invocó
    varias veces seguidas: un candidato a revisar a
    mano, no una conclusión definitiva."""
    try:
        with open(archivo, encoding="utf-8") as f:
            registros = [json.loads(linea) for linea in f]
    except FileNotFoundError:
        print(
            f"No se encontró '{archivo}'. Corre "
            "registrar_traza al menos una vez antes "
            "de revisar repeticiones."
        )
        return

    for registro in registros:
        herramientas = [
            a["herramienta"]
            for a in registro.get("acciones", [])
        ]
        for i in range(1, len(herramientas)):
            if herramientas[i] == herramientas[i - 1]:
                print(
                    f"Revisar: {registro['session_id']} usó "
                    f"'{herramientas[i]}' dos veces seguidas"
                )
                break

#--- Bloque 1: herramientas ---
load_dotenv()
modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")

# --- Cierre de sesión (función) ---
def cerrar_sesion(session_id: str):
    historiales.pop(session_id, None)



# --- Bloque 2: agente y ejecutor ---
herramientas = [
    consultar_estado_envio_detallado,
    calcular_costo_envio,
    reagendar_envio,
    generar_reembolso,
]

prompt_agente = ChatPromptTemplate.from_messages([
    (
        "system",
        "Eres un asistente que responde preguntas "
        "usando las herramientas disponibles cuando "
        "las necesites. La confirmación la pide la herramienta. "
        "Si piden un reembolso de un pedido que sigue en "
        "tránsito, ofrece primero reagendar la entrega. Si "
        "insisten en el reembolso, llama a generar_reembolso.",
    ),
    MessagesPlaceholder("chat_history"),
    ("human", "{entrada}"),
    MessagesPlaceholder("agent_scratchpad"),
])

agente = create_tool_calling_agent(
    modelo, herramientas, prompt_agente
)

ejecutor_agente = AgentExecutor(
    agent=agente,
    tools=herramientas,
    verbose=False,
    return_intermediate_steps=True,
)
# --- Bloque 3: memoria entre interacciones ---
historiales = {}

def obtener_historial(session_id: str):
    if session_id not in historiales:
        historiales[session_id] = InMemoryChatMessageHistory()
    return historiales[session_id]

agente_con_memoria = RunnableWithMessageHistory(
    ejecutor_agente,
    obtener_historial,
    input_messages_key="entrada",
    history_messages_key="chat_history",
)

if __name__ == "__main__":
    # --- Conversación: tú decides en el tercer mensaje ---
    sesion = "cliente_123"
    config = {"configurable": {"session_id": sesion}}

    def preguntar(pregunta):
        resultado = agente_con_memoria.invoke({"entrada": pregunta}, config)
        print("Agente:", resultado["output"])
        print("********************************")
        registrar_traza(sesion, pregunta, resultado)

    for pregunta in [
        "¿Dónde está mi pedido AR12345?",
        "Quiero un reembolso de $150 para ese pedido.",
    ]:
        print("Tú:", pregunta)
        preguntar(pregunta)

    while pregunta := input("Tú (enter para salir): ").strip():
        preguntar(pregunta)

    print("Registro de aprobaciones:", registro_aprobaciones)

    # --- Revisión de trazas ---
    marcar_repeticiones_sospechosas()

    # --- Bloque 4: cierre de sesión ---
    print("Sesiones antes:", list(historiales.keys()))
    cerrar_sesion(sesion)
    print("Sesiones después:", list(historiales.keys()))
