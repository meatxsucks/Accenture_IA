# Bloque 32, actividad - Paso 1: versionado del prompt de sistema de chat_tienda.py.
import difflib
import hashlib
import os
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "PEFT", "tienda"))
from chat_tienda import INSTRUCCIONES  # noqa: E402  la version activa, tal como esta en el codigo


def huella_prompt(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


class RegistroDePrompts:
    def __init__(self):
        self.versiones = []

    def registrar(self, nombre, texto, autor, nota):
        version = {
            "nombre": nombre, "huella": huella_prompt(texto), "texto": texto,
            "autor": autor, "fecha": str(date.today()), "nota": nota,
        }
        self.versiones.append(version)
        return version

    def ultima(self, nombre):
        candidatas = [v for v in self.versiones if v["nombre"] == nombre]
        return candidatas[-1] if candidatas else None


def diff_prompts(anterior, nueva):
    return list(difflib.unified_diff(
        anterior.split(), nueva.split(),
        fromfile="version_anterior", tofile="version_nueva", lineterm="",
    ))


# Antes del Bloque 31 los productos iban dentro del prompt de sistema, sin delimitar
PROMPT_V1 = (
    "Productos disponibles hoy: {catalogo} "
    "Recomienda solo productos de esta lista y cita su codigo. No inventes productos ni precios. "
    "Si el problema toca otra especialidad, dilo y ofrece derivar. Responde en maximo 5 lineas."
)

registro = RegistroDePrompts()
registro.registrar("prompt_especialista_tienda", PROMPT_V1, "matias", "version inicial")
registro.registrar("prompt_especialista_tienda", INSTRUCCIONES, "matias",
                   "agrega instruccion anti-inyeccion y delimita el contexto (Bloque 31)")

if __name__ == "__main__":
    print("=" * 65)
    print("PASO 1: versionado de mi prompt")
    print("=" * 65)
    for v in registro.versiones:
        print(v["huella"], "-", v["nota"])
    v1, v2 = registro.versiones
    print("huellas distintas?", v1["huella"] != v2["huella"])
    print("ultima version activa:", registro.ultima("prompt_especialista_tienda")["huella"])
    for linea in diff_prompts(v1["texto"], v2["texto"]):
        print(linea)
