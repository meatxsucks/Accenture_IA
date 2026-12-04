from dotenv import load_dotenv
from langchain_core.tools import tool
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
load_dotenv()
modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")


@tool
def buscar_en_documentacion(consulta: str) -> str:
    """Busca información relevante en la
    documentación interna del producto.

    Usar cuando la pregunta es sobre cómo
    funciona algo del sistema."""
    documentacion = {
        "reintentos": (
            "El cliente reintenta hasta 3 veces "
            "ante un TimeoutError, con espera "
            "creciente."
        ),
        "costos": (
            "El costo se calcula a partir de "
            "totalTokenCount, según la tarifa "
            "vigente."
        ),
    }
    for clave, texto in documentacion.items():
        if clave in consulta.lower():
            return texto
    return (
        "No se encontró información sobre esa "
        "consulta en la documentación."
    )


@tool
def calcular(expresion: str) -> str:
    """Evalúa una expresión aritmética simple,
    como '340 + 215'. Usar cuando la pregunta
    requiere un cálculo numérico."""
    permitido = set("0123456789+-*/(). ")
    if not set(expresion) <= permitido:
        return "Expresión no permitida."
    try:
        return f"{eval(expresion)}\n"
    except Exception as e:
        return f"Error al evaluar la expresión: {e}"


herramientas = [buscar_en_documentacion, calcular]

prompt_agente = ChatPromptTemplate.from_messages([
    (
        "system",
        "Eres un asistente que responde preguntas "
        "usando las herramientas disponibles cuando "
        "las necesites.",
    ),
    ("human", "{entrada}"),
    MessagesPlaceholder("agent_scratchpad"),
])

agente = create_tool_calling_agent(
    modelo, herramientas, prompt_agente
)

ejecutor_agente = AgentExecutor(
    agent=agente, tools=herramientas, verbose=True
)

resultado1 = ejecutor_agente.invoke(
    {"entrada": "¿Cuánto es 340 más 215?"}
)

resultado2 = ejecutor_agente.invoke({
    "entrada": (
        "¿Cuántas veces reintenta el cliente "
        "ante un error?"
    )
})

resultado3 = ejecutor_agente.invoke({
    "entrada": (
        "¿Cuántas veces reintenta el cliente, "
        "y cuánto sería eso multiplicado por 2?"
    )
})

print("Respuesta 1:")
salida1 = resultado1["output"]
print(salida1[0]["text"] if isinstance(salida1, list) else salida1)
print("********************************")
print("Respuesta 2:")
salida2 = resultado2["output"]
print(salida2[0]["text"] if isinstance(salida2, list) else salida2)
print("********************************")
print("Respuesta 3:")
salida3 = resultado3["output"]
print(salida3[0]["text"] if isinstance(salida3, list) else salida3)
print("********************************")