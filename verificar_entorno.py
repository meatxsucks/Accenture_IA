# Revisa librerias y claves de todos los LLM del proyecto, sin llamar a ninguna API.
import os
from importlib.metadata import version, PackageNotFoundError

from dotenv import load_dotenv

load_dotenv()

# (nombre, libreria, clave en .env): para sumar otro LLM, agrega una linea
PROVEEDORES = [
    ("Gemini (embeddings)", "langchain-google-genai", "GEMINI_API_KEY"),
    ("DeepSeek (OpenRouter)", "langchain-openrouter", "OPENROUTER_API_KEY"),
    ("Minimax (OpenRouter)", "requests", "OPENROUTER_API_KEY"),
]

problemas = 0
for nombre, libreria, clave in PROVEEDORES:
    try:
        libreria_txt = f"{libreria} {version(libreria)}"
    except PackageNotFoundError:
        libreria_txt = f"FALTA {libreria} (pip install -r requirements.txt)"
        problemas += 1

    if os.environ.get(clave):
        clave_txt = f"{clave} detectada"  # nunca se imprime el valor
    else:
        clave_txt = f"FALTA {clave} en .env"
        problemas += 1

    print(f"{nombre:<23} {libreria_txt:<32} {clave_txt}")

# servicio del Gate 2 (src/servicio_rag.py): grafo con supervision e indice persistido
for libreria in ("langgraph", "langchain-chroma"):
    try:
        print(f"{'Servicio Gate 2':<23} {libreria} {version(libreria)}")
    except PackageNotFoundError:
        print(f"{'Servicio Gate 2':<23} FALTA {libreria} (pip install -r requirements.txt)")
        problemas += 1

# indice de la tienda: se lee sin embeddings, asi que no llama a ninguna API
VECTORSTORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vectorstore")
try:
    import chromadb
    total = chromadb.PersistentClient(path=VECTORSTORE).get_collection("tienda").count()
    print(f"{'Indice tienda':<23} {total} productos en vectorstore/")
except Exception:  # no es un problema: el paso 3 del Gate 2 lo crea
    print(f"{'Indice tienda':<23} aun no existe: python src/PEFT/tienda/indexar_tienda.py")

if problemas:
    raise SystemExit(f"\nEntorno con problemas: {problemas}")
print("\nEntorno OK")
