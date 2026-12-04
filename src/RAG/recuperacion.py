import os
import re
import subprocess
import sys

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openrouter import ChatOpenRouter

# -- Configuracion: claves del .env
load_dotenv()

# -- Funciones de apoyo
def titulo(texto):
    print("\n\n" + texto)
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

# -- Recuperacion: reconecta al indice de indexar_corpus.py (nunca reindexa)
def construir_prompt(pregunta, persist_directory, k=3):
    """Recupera los k chunks mas cercanos y arma el prompt con contexto numerado."""
    vectorstore = Chroma(
        collection_name="emergencias_auto",
        embedding_function=GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"),
        persist_directory=persist_directory,
    )
    if vectorstore._collection.count() == 0:
        raise SystemExit("El indice esta vacio: ejecuta primero python src/RAG/indexar_corpus.py")
    recuperados = vectorstore.similarity_search_with_score(pregunta, k=k)

    contexto, citas = formatear_contexto(recuperados)
    return PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta), citas


# -- Checks de la actividad: lo que debe cumplirse con cualquier pregunta
def verificar(pregunta, prompt, citas, k):
    contexto = prompt.split("Contexto:\n", 1)[1].split("\n\nPregunta:", 1)[0]
    return {
        f"citas tiene {k} entradas con claves 1..{k}": list(citas) == list(range(1, k + 1)),
        "ninguna fuente es 'desconocida'": not any(v.startswith("desconocida") for v in citas.values()),
        "el prompt contiene la pregunta exacta": f"Pregunta: {pregunta}\n" in prompt,
        f"el contexto tiene bloques [1]..[{k}]": re.findall(r"^\[(\d+)\]", contexto, re.M)
        == [str(i) for i in range(1, k + 1)],
    }


if __name__ == "__main__":
    DIRECTORIO = os.path.abspath("vectorstore")
    K = 3

    # -- Paso 1: reindexar (con ids fijos se reemplazan, no se duplican)
    titulo("PASO 1: reindexando tu corpus del Bloque 24, ahora con metadata")
    indexador = os.path.join(os.path.dirname(os.path.abspath(__file__)), "indexar_corpus.py")
    resultado = subprocess.run([sys.executable, indexador], capture_output=True, text=True)
    if resultado.returncode != 0:
        raise SystemExit(resultado.stdout + resultado.stderr)
    total = len(Chroma(collection_name="emergencias_auto", persist_directory=DIRECTORIO).get()["ids"])
    print(f"Reindexados {total} chunks en vectorstore/, ahora con metadata")

    # -- Paso 2: funciones disponibles
    titulo("PASO 2: el script completo (formatear_contexto + construir_prompt)")
    print("formatear_contexto y construir_prompt definidas.")

    # -- Paso 3: dos preguntas, el contexto debe cambiar entre ellas
    titulo("PASO 3: corriendo con dos preguntas distintas (Como se prueba, chequeo 1)")
    modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")
    resultados = []
    for pregunta in ["¿Qué hago si el motor se sobrecalienta?", "¿Qué hago si fallan los frenos?"]:
        prompt, citas = construir_prompt(pregunta, DIRECTORIO, k=K)
        print(f"\nPregunta: {pregunta}")
        print(prompt.removesuffix("Respuesta:"), end="")
        print("Respuesta:")
        print(modelo.invoke(prompt).content)
        print("citas:", citas)
        print("-" * 65)
        resultados.append(verificar(pregunta, prompt, citas, K))

    # -- Checks: una sola vez, deben cumplirse en las dos preguntas
    print()
    for nombre in resultados[0]:
        print("✅" if all(r[nombre] for r in resultados) else "❌", nombre)
