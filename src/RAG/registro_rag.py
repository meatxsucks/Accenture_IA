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


if __name__ == "__main__":
    # 3 preguntas del conjunto de evaluacion (Bloque 27) con k=3, y la primera otra vez
    # con k=5: el indice tiene 5 chunks, asi que k=6 devolveria lo mismo que k=5
    corridas = [
        ("el auto bota humo por el capó", 3),
        ("piso el pedal y el auto no se detiene", 3),
        ("el auto flota sobre un charco grande", 3),
        ("el auto bota humo por el capó", 5),
    ]

    for pregunta, k in corridas:
        registro = registrar_consulta(pregunta, persist_directory=os.path.abspath("vectorstore"), k=k)
        print(json.dumps(registro, indent=2, ensure_ascii=False))

        with open("registros_latencia_costo.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
