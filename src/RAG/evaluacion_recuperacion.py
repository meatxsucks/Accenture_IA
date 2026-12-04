# Evaluacion de la recuperacion contra el retriever real (usa Gemini para los embeddings).
# Uso: python src/RAG/evaluacion_recuperacion.py [k]   (k por defecto 3)
import os
import sys
from datetime import date

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from evaluacion_rag import precision_at_k, promediar, recall_at_k

load_dotenv()

K = int(sys.argv[1]) if len(sys.argv) > 1 else 3  # chunks que recupera y que se evaluan

# -- Paso 1: conjunto de evaluacion, etiquetado leyendo el corpus antes de correr
# doc0 motor, doc1 neumaticos, doc2 frenos, doc3 aquaplaning, doc4 ninos
casos_evaluacion = [
    {"pregunta": "el auto bota humo por el capó", "ids_relevantes": {"doc0"}},
    {"pregunta": "la aguja de temperatura sube mucho", "ids_relevantes": {"doc0"}},
    {"pregunta": "se me pinchó una rueda en la carretera", "ids_relevantes": {"doc1"}},
    {"pregunta": "escuché un estallido y el volante tira para un lado", "ids_relevantes": {"doc1"}},
    {"pregunta": "piso el pedal y el auto no se detiene", "ids_relevantes": {"doc2"}},
    {"pregunta": "cuándo usar el freno de mano", "ids_relevantes": {"doc2"}},
    {"pregunta": "el auto flota sobre un charco grande", "ids_relevantes": {"doc3"}},
    {"pregunta": "manejo con lluvia fuerte y pierdo el control", "ids_relevantes": {"doc3"}},
    {"pregunta": "puedo dejar a mi hijo solo en el auto un rato", "ids_relevantes": {"doc4"}},
    {"pregunta": "hace calor y hay un bebé dentro del auto", "ids_relevantes": {"doc4"}},
    {"pregunta": "se quema un fusible", "ids_relevantes": set()},  # sin respuesta en el corpus
    {"pregunta": "cómo cambio el aceite", "ids_relevantes": set()},  # sin respuesta en el corpus
]


# -- Paso 2: correr cada caso contra el retriever real y promediar
def evaluar_recuperacion(retriever, casos, k=3):
    """Corre cada caso contra el retriever real y promedia precision y recall."""
    resultados = []
    for caso in casos:
        chunks = retriever.invoke(caso["pregunta"])
        ids_recuperados = [c.id for c in chunks][:k]
        p = precision_at_k(ids_recuperados, caso["ids_relevantes"])
        r = recall_at_k(ids_recuperados, caso["ids_relevantes"])
        resultados.append({"pregunta": caso["pregunta"], "precision": p, "recall": r})
    return resultados, promediar(x["precision"] for x in resultados), promediar(x["recall"] for x in resultados)


def linea(r):
    recall_txt = "n/a" if r["recall"] is None else f"{r['recall']:.2f}"
    return f"{r['precision']:.2f}  {recall_txt}  {r['pregunta']}"


if __name__ == "__main__":
    vectorstore = Chroma(
        collection_name="emergencias_auto",
        embedding_function=GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"),
        persist_directory=os.path.abspath("vectorstore"),
    )
    print("ids del indice:", vectorstore.get()["ids"])
    if vectorstore._collection.count() == 0:
        raise SystemExit("El indice esta vacio: ejecuta primero python src/RAG/indexar_corpus.py")
    retriever = vectorstore.as_retriever(search_kwargs={"k": K})

    resultados, precision_promedio, recall_promedio = evaluar_recuperacion(retriever, casos_evaluacion, k=K)
    print()
    for r in resultados:
        print(linea(r))
    promedio = f"promedio -> precision: {precision_promedio:.3f}  recall: {recall_promedio:.3f}"
    print("\n" + promedio)

    # -- Paso 3: guardar el registro (un archivo por k, para poder comparar)
    nombre = "resultados_evaluacion.txt" if K == 3 else f"resultados_evaluacion_k{K}.txt"
    with open(nombre, "w", encoding="utf-8") as archivo:
        archivo.write(f"Fecha: {date.today()}\n")
        archivo.write(f"Configuracion: k={K}, chunk_size=300, chunk_overlap=50\n\n")
        archivo.write("\n".join(linea(r) for r in resultados))
        archivo.write(f"\n\n{promedio}\n")
    print(f"Resultados guardados en {nombre}")
