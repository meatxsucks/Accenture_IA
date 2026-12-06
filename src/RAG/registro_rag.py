# Registro real de latencia y tokens del flujo RAG (Bloque 28, actividad core).
import json
import os
import time
from contextlib import contextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openrouter import ChatOpenRouter

from recuperacion import PROMPT_TEMPLATE

load_dotenv()


def formatear_contexto(chunks_recuperados):
    lineas = []
    for i, doc in enumerate(chunks_recuperados, start=1):
        lineas.append(f"[{i}] {doc.page_content}")
    return "\n\n".join(lineas)


@contextmanager
def medir(tiempos, etapa):
    inicio = time.perf_counter()
    yield
    tiempos[etapa] = time.perf_counter() - inicio


def registrar_consulta(pregunta, persist_directory, k=3):
    """Corre una consulta RAG real, midiendo tiempo por etapa y tokens reales
    de la respuesta del modelo."""
    tiempos = {}

    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    chat_model = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")

    with medir(tiempos, "embed_y_busqueda"):
        vectorstore = Chroma(
            collection_name="emergencias_auto",  # sin esto abre una coleccion vacia
            persist_directory=persist_directory,
            embedding_function=embeddings,
        )
        retriever = vectorstore.as_retriever(search_kwargs={"k": k})
        chunks = retriever.invoke(pregunta)

    contexto = formatear_contexto(chunks)
    prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)

    with medir(tiempos, "generacion"):
        respuesta = chat_model.invoke(prompt)

    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pregunta": pregunta,
        "k": k,
        "tiempos_ms": {etapa: round(s * 1000, 2) for etapa, s in tiempos.items()},
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
        "tokens": dict(respuesta.usage_metadata) if respuesta.usage_metadata else None,
    }
    return registro


ARCHIVO = "registros_latencia_costo.jsonl"


def titulo(texto):
    print("=" * 65)
    print(texto)
    print("=" * 65)


def guardar(registro):
    with open(ARCHIVO, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    directorio = os.path.abspath("vectorstore")
    # 3 preguntas del conjunto de evaluacion (Bloque 27)
    preguntas = [
        "el auto bota humo por el capó",
        "piso el pedal y el auto no se detiene",
        "el auto flota sobre un charco grande",
    ]

    titulo("PASO 1: registrando 3 consultas distintas (Como se prueba, chequeo 1)")
    registros = [registrar_consulta(p, directorio, k=3) for p in preguntas]
    for r in registros:
        guardar(r)
    print(json.dumps(registros, indent=2, ensure_ascii=False))

    # k=5 y no 6: el indice tiene 5 chunks
    titulo("PASO 2: misma pregunta con k=3 y k=5 (Como se prueba, chequeo 2)")
    for k in (3, 5):
        r = registrar_consulta(preguntas[0], directorio, k=k)
        guardar(r)
        print(f"k={k} -> input_tokens: {r['tokens']['input_tokens']}")

    titulo("PASO 3: confirmando el archivo de registros")
    with open(ARCHIVO, encoding="utf-8") as f:
        print(f"{ARCHIVO} tiene {sum(1 for _ in f)} lineas (una por corrida)")
