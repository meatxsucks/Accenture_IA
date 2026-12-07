# Indexa el catalogo de los 5 especialistas en Chroma: 1 chunk por producto,
# con metadata {especialidad, codigo, estado} para poder filtrar por especialidad.
# Cuando cambie el catalogo: edita especialistas/*.md y vuelve a correr este script.
import glob
import hashlib
import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

CARPETA = os.path.join(os.path.dirname(__file__), "especialistas")
# vectorstore/ en la raiz del repo, sin depender de la carpeta desde donde se ejecute
PERSIST_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "vectorstore"))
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
                                 metadata={"especialidad": especialidad, "codigo": codigo, "estado": estado,
                                           "huella": hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]}))
    return docs


def leer_todo():
    return [d for r in sorted(glob.glob(os.path.join(CARPETA, "*.md"))) for d in leer_catalogo(r)]


def actualizar_indice(vectorstore, docs):
    """Actualizacion incremental (Bloque 25): solo embebe productos nuevos o cambiados
    (huella distinta) y borra los que salieron del catalogo. Ids = codigo de producto."""
    guardado = vectorstore.get(include=["metadatas"])
    huellas = {i: (m or {}).get("huella") for i, m in zip(guardado["ids"], guardado["metadatas"])}
    actuales = {d.metadata["codigo"]: d for d in docs}
    sobran = [i for i in huellas if i not in actuales]
    cambiados = [d for c, d in actuales.items() if huellas.get(c) != d.metadata["huella"]]
    if sobran:
        vectorstore.delete(ids=sobran)
    if cambiados:
        vectorstore.add_documents(cambiados, ids=[d.metadata["codigo"] for d in cambiados])  # upsert
    return len(cambiados), len(sobran)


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

    titulo("PASO 2: actualizar el indice en Chroma (solo lo nuevo o cambiado llama a la API)")
    vectorstore = Chroma(collection_name=COLECCION, embedding_function=embeddings,
                         persist_directory=PERSIST_DIR)
    cambiados, borrados = actualizar_indice(vectorstore, docs)
    print(f"{cambiados} productos nuevos o cambiados, {borrados} borrados del catalogo")
    print(f"{vectorstore._collection.count()} chunks en la coleccion '{COLECCION}'")

    titulo("PASO 3: busqueda de prueba filtrada por especialidad")
    pregunta = "pintura para un baño con humedad"
    print(f"pregunta: {pregunta}")
    print("respuestas filtradas por especialidad 'pinturas':")
    for doc in vectorstore.similarity_search(pregunta, k=2, filter={"especialidad": "pinturas"}):
        print("-", doc.page_content)
