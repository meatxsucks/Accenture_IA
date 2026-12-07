from importlib.metadata import version, PackageNotFoundError

try:
    print("langchain-core instalado, versión", version("langchain-core"))
except PackageNotFoundError:
    raise SystemExit("Falta la librería. Ejecuta: pip install langchain-core")

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models.fake import FakeListLLM

print("Importaciones correctas")
