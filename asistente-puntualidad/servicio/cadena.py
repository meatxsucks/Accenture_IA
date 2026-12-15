# Cadena del asistente: recuperar -> construir_prompt -> generar -> empaquetar.

import re
import unicodedata

from servicio.contratos import Fragmento, exigir

FUENTES = ["programa_operacion", "posiciones"]

SALIDAS = {
    ("506", "ida", "punta_manana"): {"programadas": 10, "observadas": 8},
    ("506", "regreso", "punta_manana"): {"programadas": 10, "observadas": 9},
    ("210", "ida", "punta_tarde"): {"programadas": 12, "observadas": 9},
}
SERVICIOS = {servicio for servicio, _, _ in SALIDAS}
SENTIDOS = {"ida": ("ida",), "regreso": ("regreso", "vuelta")}
FRANJAS_SIN_DATOS = ("noche", "madrugada", "mediodia")
SIN_INFORMACION = "No encuentro ese servicio o no tiene datos en esa franja."


def cumplimiento(servicio, sentido, franja):
    salidas = SALIDAS.get((servicio, sentido, franja))
    if salidas is None:
        return None
    porcentaje = round(100 * salidas["observadas"] / salidas["programadas"], 1)
    return porcentaje, FUENTES

def sin_tildes(texto):
    """Quita las tildes, escritas como letra o como signo suelto."""
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c))
def recuperar(pregunta):
    """Devuelve los fragmentos de datos que sirven a la pregunta."""
    consulta = sin_tildes(pregunta.lower().replace("ñ", "n"))
    dichas = re.findall(r"\b\w+\b", consulta)
    codigos = [c for c in dichas if c in SERVICIOS]
    if not codigos or any(f in consulta for f in FRANJAS_SIN_DATOS):
        return []
    servicio = codigos[0]
    sentidos = [
        sentido
        for sentido, palabras in SENTIDOS.items()
        if any(p in dichas for p in palabras)
    ]
    franja = "punta_tarde" if "tarde" in consulta else "punta_manana"
    fragmentos = []
    for sentido in sentidos or ["ida"]:
        resultado = cumplimiento(servicio, sentido, franja)
        if resultado is None:
            continue
        porcentaje, _ = resultado
        salidas = SALIDAS[(servicio, sentido, franja)]
        fragmentos += [
            {
                "fuente": "programa_operacion",
                "texto": f"El servicio {servicio} ({sentido}, {franja}) cumplio el "
                f"{porcentaje} % de las salidas programadas.",
            },
            {
                "fuente": "posiciones",
                "texto": f"Se observaron {salidas['observadas']} de "
                f"{salidas['programadas']} salidas.",
            },
        ]
    return fragmentos

INSTRUCCION = "Responde usando todo el contexto. Si no alcanza, dilo."
def construir_prompt(pregunta, fragmentos):
    """Arma el texto que se le entrega al modelo."""
    contexto = "\n".join(f"- {f['texto']}" for f in fragmentos)
    return (
        f"{INSTRUCCION}\n"
        f"Contexto:\n{contexto}\n"
        f"Pregunta: {pregunta}"
    )


class ModeloSimulado:
    """Hace de modelo sin red ni clave: usa la primera linea."""

    def generar(self, prompt):
        instruccion, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [
            ln[2:] for ln in contexto.splitlines() if ln[:2] == "- "
        ]
        if lineas and "todo el contexto" in instruccion:
            return " ".join(lineas)
        return lineas[0] if lineas else SIN_INFORMACION


def empaquetar(texto, fragmentos):
    """Devuelve el texto y las fuentes, sin repetir."""
    fuentes = []
    for fragmento in fragmentos:
        if fragmento["fuente"] not in fuentes:
            fuentes.append(fragmento["fuente"])
    return texto, fuentes


def ejecutar(pregunta, modelo=None):
    modelo = modelo or ModeloSimulado()
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    return empaquetar(texto, fragmentos)
