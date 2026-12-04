import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openrouter import ChatOpenRouter
from langchain_chroma import Chroma
from langchain_text_splitters import CharacterTextSplitter, RecursiveCharacterTextSplitter

# 1. Cargar las variables del archivo .env
load_dotenv()

# 2. Verificar la clave antes de llamar a la API
#if not os.environ.get("GEMINI_API_KEY"):
#    raise SystemExit('Falta GEMINI_API_KEY. Defínela en tu archivo ".env" y vuelve a ejecutar.')

if not os.environ.get("OPENROUTER_API_KEY"):
    raise SystemExit('Falta OPENROUTER_API_KEY. Defínela en tu archivo ".env" y vuelve a ejecutar.')

parrafo = """
Trabajando.com ,Chile S.A., asegura la máxima reserva y protección de aquellos datos de carácter personal (los 'Datos Personales') que los usuarios del sitio en Internet de su propiedad ('Usuarios'), ubicado en la dirección electrónica www.trabajando.com ('Sitio'), ingresen al sitio con el fin de utilizar los servicios de éste. Asimismo, Trabajando.com asegura la debida reserva de la información confidencial que las empresas que han suscrito contratos con Trabajando.com ('Clientes'), ingresen a Trabajando.com con ocasión de la contratación de los servicios ofrecidos en el Sitio o por el uso del Sitio. Con este objeto, Trabajando.com ha desarrollado la presente política de privacidad y protección de datos personales (la 'Política de Privacidad y Protección de Datos Personales').
Trabajando.com proporciona a los Usuarios y a los Clientes los recursos técnicos adecuados para que tomen conocimiento de la presente Política de Privacidad y Protección de Datos Personales y de cualquier otra información que pueda ser relevante, constituyendo el ingreso de Datos Personales o información confidencial en el Sitio la manifestación expresa de su consentimiento a la presente Política de Privacidad y Protección de Datos Personales.
Los Datos Personales de los Usuarios no son entregados por Trabajando.com a terceros, sino sólo a los Clientes y siempre que el Usuario así lo decida, según se describe en esta Política de Privacidad y Protección de Datos Personales.
Toda entrega a terceros de Datos Personales de Usuarios o información confidencial de Clientes, debe ser previamente autorizada por los Usuarios o Clientes titulares de dichos Datos Personales o información confidencial. Sin embargo, su uso con fines estadísticos no requiere de dicha autorización previa.
"""
pregunta=" ¿Quién se hace responsable en caso de fuga de información?"

# 3. Modelos: uno crea vectores (embeddings) y otro redacta la respuesta
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")

# 4. Prueba de conexión: un vector del texto completo (si falla, avisa y termina)
try:
    vector = embeddings.embed_query(parrafo)
except Exception as error:
    mensaje = str(error)
    if "429" in mensaje or "RESOURCE_EXHAUSTED" in mensaje:
        print("Límite de peticiones alcanzado. Espera un minuto y vuelve a ejecutar.")
    elif "API key" in mensaje or "401" in mensaje or "403" in mensaje:
        print('La API rechazó tu clave. Revisa el valor de GEMINI_API_KEY en tu ".env".')
    else:
        print("No se pudo generar el embedding:", type(error).__name__)
    print("Detalle técnico:", mensaje)
    raise SystemExit(1)

# 5a. Chunking de tamaño fijo: solo se imprime, para comparar (no se guarda)
splitter_fijo = CharacterTextSplitter(
    separator="", chunk_size=110, chunk_overlap=0
)
chunks_fijo = splitter_fijo.split_text(parrafo)

print("=========== FIJO ===========")
for i, chunk in enumerate(chunks_fijo):
    print(f"--- chunk {i} ({len(chunk)} caracteres) ---")
    print(chunk)

# 5b. Chunking recursivo: corta en párrafos o espacios antes que en medio de una palabra
splitter_recursivo = RecursiveCharacterTextSplitter(
    chunk_size=110, chunk_overlap=20,
)
chunks_recursivo = splitter_recursivo.split_text(parrafo)

print("=========== RECURSIVO ===========")
for i, chunk in enumerate(chunks_recursivo):
    print(f"--- chunk {i} ({len(chunk)} caracteres) ---")
    print(chunk)

# 6. Chunking por párrafo: estos son los que se guardan
chunks = [linea for linea in parrafo.splitlines() if linea.strip()]


# 7. Abrir (o crear) la base de datos local en ./chroma_db
vector_store = Chroma(
    collection_name="politica_privacidad",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)

# 8. Indexar: guarda cada párrafo con su vector (ids fijos = no se duplica)
vector_store.add_texts(chunks, ids=[f"chunk_{i}" for i in range(len(chunks))])
print(f"{len(chunks)} chunks guardados en Chroma.")


# 9. Recuperar: los 3 párrafos más parecidos a la pregunta
encontrados = vector_store.similarity_search(pregunta, k=3)
contexto = "\n\n".join(doc.page_content for doc in encontrados)
for doc in encontrados:
    print("-", doc.page_content[:100])
    
# 10. Responder: DeepSeek recibe solo esos 3 párrafos
respuesta = modelo.invoke(
    f"Responde usando solo este contexto:\n{contexto}\n\n"
    f"Pregunta: {pregunta}\n"
    "Responde primero en una frase directa y, si el texto no lo dice "
    "expresamente, acláralo."
)

# 11. Mostrar el resultado
print(len(vector))
print(vector[:5])
print(respuesta.content)