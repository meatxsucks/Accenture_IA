# Latencia y costo de una consulta RAG sobre tu indice real (emergencias_auto, Gemini).
import os
import time
from contextlib import contextmanager

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from recuperacion import PROMPT_TEMPLATE

load_dotenv()
tiempos = {}


# -- Medir cuanto tarda cada etapa por separado
@contextmanager
def medir(etapa):
    inicio = time.perf_counter()
    yield
    tiempos[etapa] = time.perf_counter() - inicio


# -- Tu indice: el mismo que arma indexar_corpus.py
pregunta = "¿Qué hago si el motor se sobrecalienta?"

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vectorstore = Chroma(
    collection_name="emergencias_auto",
    embedding_function=embeddings,
    persist_directory=os.path.abspath("vectorstore"),
)

with medir("embed_query"):
    vector = embeddings.embed_query(pregunta)

with medir("busqueda_vectorial"):
    chunks = vectorstore.similarity_search(pregunta, k=3)

for etapa, segundos in tiempos.items():
    print(f"{etapa}: {segundos * 1000:.2f} ms")
print(f"total medido: {sum(tiempos.values()) * 1000:.2f} ms")


# -- Tokens: el prompt RAG lleva la pregunta mas todo el contexto recuperado
contexto = "\n\n".join(f"[{i}] {c.page_content}" for i, c in enumerate(chunks, start=1))
prompt_con_rag = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)


def aprox_tokens(texto):
    """Aproximacion habitual para espanol/ingles: ~4 caracteres por token."""
    return len(texto) // 4


print("pregunta sola:")
print("  caracteres:", len(pregunta))
print("  tokens aprox:", aprox_tokens(pregunta))
print("\nprompt RAG completo (con contexto de 3 chunks):")
print("  caracteres:", len(prompt_con_rag))
print("  tokens aprox:", aprox_tokens(prompt_con_rag))
print("\nfactor de crecimiento:", round(len(prompt_con_rag) / len(pregunta), 1), "x")


# -- Costo: entrada y salida, cada una con su tarifa
def calcular_costo(tokens_entrada, tokens_salida, tarifa_entrada_x1000, tarifa_salida_x1000):
    costo_entrada = (tokens_entrada / 1000) * tarifa_entrada_x1000
    costo_salida = (tokens_salida / 1000) * tarifa_salida_x1000
    return costo_entrada + costo_salida



# DeepSeek 4.1 Flash en OpenRouter: $0.0342 / $0.1368 por millon (docs/decision-arquitectura.md, 2026-10-21)
DEEPSEEK_ENTRADA_X1000 = 0.0342 / 1000
DEEPSEEK_SALIDA_X1000 = 0.1368 / 1000

tokens_salida_estimados = 60  # el largo de la respuesta no cambia por usar RAG o no

costo_sin_rag = calcular_costo(aprox_tokens(pregunta), tokens_salida_estimados, DEEPSEEK_ENTRADA_X1000, DEEPSEEK_SALIDA_X1000)
costo_con_rag = calcular_costo(aprox_tokens(prompt_con_rag), tokens_salida_estimados, DEEPSEEK_ENTRADA_X1000, DEEPSEEK_SALIDA_X1000)

print(f"costo sin RAG: ${costo_sin_rag:.6f}")
print(f"costo con RAG: ${costo_con_rag:.6f}")
print(f"aumento: {costo_con_rag / costo_sin_rag:.2f}x")


# -- Costo por modelo: Gemini solo cobra el embedding de la pregunta (no tiene salida)
# Gemini Embedding: $0.15 por millon de entrada, nivel pagado (ai.google.dev/gemini-api/docs/pricing, 2026-12-06)
GEMINI_EMBEDDINGS_X1000 = 0.15 / 1000

costo_gemini = calcular_costo(aprox_tokens(pregunta), 0, GEMINI_EMBEDDINGS_X1000, 0)
print(f"\nGemini (embedding de la pregunta): ${costo_gemini:.7f}")
print(f"DeepSeek (prompt + respuesta):     ${costo_con_rag:.6f}")
print(f"total por consulta:                ${costo_gemini + costo_con_rag:.6f}")
