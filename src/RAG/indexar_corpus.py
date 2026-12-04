from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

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
chunks = splitter.create_documents(corpus)

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="vectorstore/",
)

print(f"Indexados {len(chunks)} chunks en vectorstore/")
print(vectorstore._collection.count())