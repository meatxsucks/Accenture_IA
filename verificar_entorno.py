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

if problemas:
    raise SystemExit(f"\nEntorno con problemas: {problemas}")
print("\nEntorno OK")
