# Precision@k y recall@k del retriever de la tienda (Bloque 27) sobre los 20 mensajes de prueba.
# Busca igual que chat_tienda.responder: k=3 filtrado por la especialidad correcta del caso
import json
import os
import sys

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from indexar_tienda import COLECCION, PERSIST_DIR, leer_todo, titulo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "RAG"))
from evaluacion_rag import evaluar  # noqa: E402

TIENDA = os.path.dirname(__file__)
K = 3

if __name__ == "__main__":
    with open(os.path.join(TIENDA, "mensajes_prueba.json"), encoding="utf-8") as f:
        casos = json.load(f)

    titulo("PASO 1: revisar las etiquetas (sin API)")
    especialidad_de = {d.metadata["codigo"]: d.metadata["especialidad"] for d in leer_todo()}
    for c in casos:
        for codigo in c["esperados"]:
            assert especialidad_de.get(codigo) == c["especialidad"], f"etiqueta invalida {codigo}: {c['mensaje']}"
    print(f"{len(casos)} casos etiquetados, todos los codigos existen en su especialidad")

    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit('Falta GEMINI_API_KEY. Definela en tu archivo ".env" y vuelve a ejecutar.')
    vectorstore = Chroma(collection_name=COLECCION, persist_directory=PERSIST_DIR,
                         embedding_function=GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"))
    assert vectorstore._collection.count(), "indice vacio: corre primero indexar_tienda.py"

    titulo(f"PASO 2: precision @{K} y recall @{K} contra el indice real")
    filtro = {c["mensaje"]: c["especialidad"] for c in casos}

    def buscar(mensaje):
        docs = vectorstore.similarity_search(mensaje, k=K, filter={"especialidad": filtro[mensaje]})
        return [d.metadata["codigo"] for d in docs]

    resultados, precision, recall = evaluar(
        [{"pregunta": c["mensaje"], "ids_relevantes": set(c["esperados"])} for c in casos], buscar, K)
    for r in resultados:
        print(f"{r['pregunta']:<42} precision {r['precision']:.2f}  recall {r['recall']:.2f}")
    techo = sum(min(len(c["esperados"]), K) / K for c in casos) / len(casos)
    print(f"\nprecision@{K} promedio: {precision}  (techo posible: {techo:.3f})")
    print(f"recall@{K} promedio:    {recall}")

    with open(os.path.join(TIENDA, "resultados_recuperacion.json"), "w", encoding="utf-8") as f:
        json.dump({"k": K, "precision": precision, "recall": recall, "techo_precision": round(techo, 3),
                   "casos": resultados}, f, ensure_ascii=False, indent=2)
    print("guardado en resultados_recuperacion.json")
