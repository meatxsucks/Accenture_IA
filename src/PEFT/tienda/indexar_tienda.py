# Indexa el catalogo de los 5 especialistas en Chroma: 1 chunk por producto,
# con metadata {especialidad, codigo, estado} para poder filtrar por especialidad.
# Cuando cambie el catalogo: edita especialistas/*.md y vuelve a correr este script.
import glob
import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

CARPETA = os.path.join(os.path.dirname(__file__), "especialistas")
PERSIST_DIR = os.path.abspath("vectorstore")
COLECCION = "tienda"


def titulo(texto):
    print("\n" + "=" * 65)
    print(texto)
    print("=" * 65)


def leer_catalogo(ruta):
    """Devuelve un Document por cada fila de la tabla del catalogo."""
    especialidad = os.path.splitext(os.path.basename(ruta))[0]
    docs = []
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            # filas de producto: la primera celda es un codigo tipo "PIN-417"
            if len(celdas) != 4 or "-" not in celdas[0] or not celdas[0][:3].isupper():
                continue
            codigo, producto, precio, estado = celdas
            estado = estado.replace("**", "")
            texto = f"{producto} ({codigo}). Precio {precio}. Estado: {estado}. Especialidad: {especialidad}."
            docs.append(Document(page_content=texto,
                                 metadata={"especialidad": especialidad, "codigo": codigo, "estado": estado}))
    return docs


if __name__ == "__main__":
    titulo("PASO 1: leer el catalogo de cada especialista (sin gastar API)")
    docs = []
    for ruta in sorted(glob.glob(os.path.join(CARPETA, "*.md"))):
        del_especialista = leer_catalogo(ruta)
        print(f"{os.path.basename(ruta):<18} {len(del_especialista)} productos")
        docs += del_especialista
    print(f"{len(docs)} chunks en total")
    print("ejemplo:", docs[0].page_content)
    assert len(docs) == len({d.metadata["codigo"] for d in docs}), "hay codigos repetidos"

    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit('Falta GEMINI_API_KEY. Definela en tu archivo ".env" y vuelve a ejecutar.')
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

    titulo("PASO 2: indexar en Chroma (esto llama a la API)")
    # se borra la coleccion antes, para que los productos que salieron del catalogo no queden
    Chroma(collection_name=COLECCION, embedding_function=embeddings,
           persist_directory=PERSIST_DIR).delete_collection()
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        ids=[d.metadata["codigo"] for d in docs],
        collection_name=COLECCION,
        persist_directory=PERSIST_DIR,
    )
    print(f"{vectorstore._collection.count()} chunks en la coleccion '{COLECCION}'")

    titulo("PASO 3: busqueda de prueba filtrada por especialidad")
    pregunta = "pintura para un baño con humedad"
    print(f"pregunta: {pregunta}")
    print("respuestas filtradas por especialidad 'pinturas':")
    for doc in vectorstore.similarity_search(pregunta, k=2, filter={"especialidad": "pinturas"}):
        print("-", doc.page_content)
