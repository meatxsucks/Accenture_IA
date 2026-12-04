import os
import time

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

PERSIST_DIR = os.path.abspath("vectorstore")


def titulo(texto):
    print("\n" + "=" * 62)
    print(texto)
    print("=" * 62)


# Corpus: guía "¿qué pasa si...?" para emergencias al volante
corpus = [
    "Si el motor se sobrecalienta: apague el aire acondicionado, encienda la "
    "calefacción y detenga el auto en un lugar seguro. No siga conduciendo y no "
    "abra el capó hasta que el motor se enfríe, porque puede quemarse.",
    "Si revienta un neumático: escuchará un estallido y el volante tirará hacia "
    "un lado. No frene bruscamente, sujete el volante con las dos manos para ir "
    "recto y luego salga a un lugar seguro para cambiar la rueda.",
    "Si fallan los frenos: mantenga la calma y concéntrese en detener el auto. A "
    "baja velocidad use el freno de mano de forma suave. A alta velocidad evítelo, "
    "porque el auto podría volcar.",
    "Si el auto patina sobre agua (aquaplaning): levante suavemente el pie del "
    "acelerador, mantenga el volante recto y no frene bruscamente hasta que los "
    "neumáticos recuperen el contacto con el asfalto.",
    "Si deja niños solos en el auto: podrían arrancarlo, mover la palanca de "
    "cambios o lastimarse con las ventanas, y la temperatura interior puede "
    "volverse peligrosa. Nunca los deje sin vigilancia ni con las llaves.",
]

splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
fuentes = ["motor.md", "neumaticos.md", "frenos.md", "aquaplaning.md", "ninos.md"]
chunks = splitter.create_documents(corpus, metadatas=[{"fuente": f} for f in fuentes])
ids = [f"doc{i}" for i in range(len(chunks))]  # predecibles: se usan para evaluar (Bloque 27)

titulo("PASO 1: chunking del corpus")
print(f"{len(chunks)} chunks generados")
for i, chunk in enumerate(chunks):
    print(f"--- chunk {i} ({len(chunk.page_content)} caracteres) ---")
    print(chunk.page_content)

titulo("PASO 2: verificando integridad de los chunks (sin gastar API)")
textos = [c.page_content for c in chunks]
print("chunks vacios:", [i for i, t in enumerate(textos) if not t.strip()])
print("hay duplicados:", len(textos) != len(set(textos)))
print("total de caracteres en los chunks:", sum(len(t) for t in textos))
print("total de caracteres en el corpus original:", sum(len(d) for d in corpus))

if not os.environ.get("GEMINI_API_KEY"):
    raise SystemExit('Falta GEMINI_API_KEY. Defínela en tu archivo ".env" y vuelve a ejecutar.')

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")


def con_reintentos(operacion, max_intentos=4, espera_inicial=5):
    espera = espera_inicial
    for intento in range(1, max_intentos + 1):
        try:
            return operacion()
        except Exception as error:
            mensaje = str(error)
            es_limite = "429" in mensaje or "RESOURCE_EXHAUSTED" in mensaje
            if not es_limite or intento == max_intentos:
                raise
            print(f"Límite de peticiones alcanzado. Reintento {intento} de {max_intentos - 1} en {espera} s...")
            time.sleep(espera)
            espera *= 2


titulo("PASO 3 y 4: embeddings e indexacion en Chroma (esto llama a la API)")
try:
    vectorstore = con_reintentos(
        lambda: Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            ids=ids,
            collection_name="emergencias_auto",
            persist_directory=PERSIST_DIR,
        )
    )
except Exception as error:
    mensaje = str(error)
    if "429" in mensaje or "RESOURCE_EXHAUSTED" in mensaje:
        print("Límite de peticiones alcanzado. Espera un minuto y vuelve a ejecutar.")
    elif "API key" in mensaje or "401" in mensaje or "403" in mensaje:
        print('La API rechazó tu clave. Revisa el valor de GEMINI_API_KEY en tu ".env".')
    else:
        print("No se pudo indexar el corpus:", type(error).__name__)
    print("Detalle técnico:", mensaje)
    raise SystemExit(1)

print(f"Indexados {len(chunks)} chunks en vectorstore/")

titulo("PASO 5: verificar la persistencia (reconectando, sin recalcular)")
vectorstore_recargado = Chroma(
    collection_name="emergencias_auto",
    embedding_function=embeddings,
    persist_directory=PERSIST_DIR,
)
print(vectorstore_recargado._collection.count())
