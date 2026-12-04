import os
import re

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openrouter import ChatOpenRouter

# -- Configuracion: claves del .env
load_dotenv()

# -- Indice: mismo modelo de embeddings y coleccion que indexar_corpus.py
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vectorstore = Chroma(
    collection_name="emergencias_auto",
    embedding_function=embeddings,
    persist_directory=os.path.abspath("vectorstore"),
)

# -- Funciones de apoyo
def titulo(texto):
    print("\n" + "=" * 65)
    print(texto)
    print("=" * 65)


def formatear_contexto(chunks_recuperados):
    """Arma un bloque de contexto numerado para el prompt, y un mapa
    numero -> fuente para reconstruir la cita despues."""
    lineas = []
    citas = {}
    for i, (doc, score) in enumerate(chunks_recuperados, start=1):
        fuente = doc.metadata.get("fuente", "desconocida")
        lineas.append(f"[{i}] {doc.page_content}")
        citas[i] = f"{fuente} (distancia {score:.3f})"
    contexto = "\n\n".join(lineas)
    return contexto, citas


# -- Prompt que obliga al modelo a citar
PROMPT_TEMPLATE = """Responde la pregunta usando SOLO el contexto de abajo. Cita la \
fuente de cada afirmacion con su numero entre corchetes, como [1]. Si el contexto no \
alcanza para responder, dilo explicitamente en vez de inventar.

Contexto:
{contexto}

Pregunta: {pregunta}

Respuesta:"""

# -- Recuperacion: los 3 chunks mas cercanos (menor distancia = mas parecido)
pregunta = input("¿Qué pasa si...? ")
recuperados = vectorstore.similarity_search_with_score(pregunta, k=3)

# -- Paso 1: texto y metadata de cada chunk
titulo("PASO 1: chunks recuperados con metadata de fuente")
for doc, _ in recuperados:
    print(repr(doc.page_content[:40]), "->", doc.metadata)

# -- Paso 2: contexto numerado y mapa de citas
contexto, citas = formatear_contexto(recuperados)

titulo("PASO 2: formateando el contexto numerado")
print(contexto)
print(citas)

# -- Paso 3: armar el prompt con el contexto y la pregunta
prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)
titulo("PASO 3: el prompt dinamico, instruyendo al modelo a citar")
print(prompt)

# -- Respuesta del modelo
respuesta = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash").invoke(prompt).content
print("\nRespuesta del modelo:")
print(respuesta)

# -- Citas: traducir cada [n] de la respuesta a su fuente
print("\nCitas:")
# acepta [1] y tambien [1, 2]
numeros = [int(n) for grupo in re.findall(r"\[([\d,\s]+)\]", respuesta) for n in re.findall(r"\d+", grupo)]
for n in dict.fromkeys(numeros):
    print(f"Cita [{n}]: {citas.get(n, 'Cita invalida / no encontrada')}")
if not numeros:
    print("La respuesta no cito ninguna fuente.")
