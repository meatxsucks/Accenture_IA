# Evaluacion de la recuperacion contra el retriever real (usa Gemini para los embeddings).
import os
from datetime import date

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from evaluacion_rag import precision_at_k, promediar, recall_at_k, titulo

load_dotenv()

K = 3  # chunks que recupera y que se evaluan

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
    if vectorstore._collection.count() == 0:
        raise SystemExit("El indice esta vacio: ejecuta primero python src/RAG/indexar_corpus.py")

    def corrida(k):
        """Evalua con k chunks e imprime una linea por pregunta y el promedio."""
        retriever = vectorstore.as_retriever(search_kwargs={"k": k})
        resultados, p, r = evaluar_recuperacion(retriever, casos_evaluacion, k=k)
        for fila in resultados:
            print(linea(fila))
        print(f"promedio -> precision: {p:.3f}  recall: {r:.3f}")
        return resultados, p, r

    titulo("PASO 1: tu conjunto de evaluacion (mismo corpus de siempre)")
    for caso in casos_evaluacion:
        print(f" {caso['pregunta']!r} -> relevantes: {caso['ids_relevantes'] or '{}'}")

    titulo(f"PASO 2: primera corrida, k={K} (Como se prueba, chequeo 1 de 2)")
    resultados, precision_promedio, recall_promedio = corrida(K)

    titulo(f"PASO 3: segunda corrida, k={K} otra vez -- debe dar identico")
    segunda = corrida(K)
    print("\nIdentico a la primera corrida:", segunda == (resultados, precision_promedio, recall_promedio))

    titulo("PASO 4: tercera corrida, k=5 (Como se prueba, chequeo 2)")
    _, p5, r5 = corrida(5)
    print(f"\nrecall subio o se mantuvo (k={K} -> k=5):", r5 >= recall_promedio)
    print(f"precision bajo o se mantuvo (k={K} -> k=5):", p5 <= precision_promedio)

    # -- Guardar el registro de la corrida con k=3
    promedio = f"promedio -> precision: {precision_promedio:.3f}  recall: {recall_promedio:.3f}"
    nombre = "resultados_evaluacion.txt"
    with open(nombre, "w", encoding="utf-8") as archivo:
        archivo.write(f"Fecha: {date.today()}\n")
        archivo.write(f"Configuracion: k={K}, chunk_size=300, chunk_overlap=50\n\n")
        archivo.write("\n".join(linea(r) for r in resultados))
        archivo.write(f"\n\n{promedio}\n")
    print(f"Resultados guardados en {nombre}")
