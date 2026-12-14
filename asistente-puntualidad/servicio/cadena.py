# Cadena del asistente: recuperar -> construir_prompt -> generar -> empaquetar.
# Datos simulados del Gate 3: salidas programadas (programa de operacion)
# y salidas observadas (posiciones GPS). Despues se reemplazan por la
# lectura de SQLite; la API solo necesita lo que devuelve cada funcion.
import re

from servicio.contratos import Fragmento, exigir

FUENTES = ["programa_operacion", "posiciones"]

SALIDAS = {
    ("506", "ida", "punta_manana"): {"programadas": 10, "observadas": 8},
    ("506", "regreso", "punta_manana"): {"programadas": 10, "observadas": 9},
    ("210", "ida", "punta_tarde"): {"programadas": 12, "observadas": 9},
}
SERVICIOS = {servicio for servicio, _, _ in SALIDAS}

SIN_INFORMACION = "No encuentro ese servicio o no tiene datos en esa franja."


def cumplimiento(servicio, sentido, franja):
    salidas = SALIDAS.get((servicio, sentido, franja))
    if salidas is None:
        return None
    porcentaje = round(100 * salidas["observadas"] / salidas["programadas"], 1)
    return porcentaje, FUENTES


def recuperar(pregunta):
    """Devuelve los fragmentos de datos que sirven a la pregunta."""
    consulta = pregunta.lower().replace("ñ", "n")
    codigos = [c for c in re.findall(r"\b\w+\b", consulta) if c in SERVICIOS]
    if not codigos:
        return []
    servicio = codigos[0]
    sentido = "regreso" if "regreso" in consulta or "vuelta" in consulta else "ida"
    franja = "punta_tarde" if "tarde" in consulta else "punta_manana"
    resultado = cumplimiento(servicio, sentido, franja)
    if resultado is None:
        return []
    porcentaje, _ = resultado
    salidas = SALIDAS[(servicio, sentido, franja)]
    return [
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


def construir_prompt(pregunta, fragmentos):
    """Arma el texto que se le entrega al modelo."""
    contexto = "\n".join(f"- {f['texto']}" for f in fragmentos)
    return (
        "Responde solo con el contexto. Si no alcanza, dilo.\n"
        f"Contexto:\n{contexto}\n"
        f"Pregunta: {pregunta}"
    )


class ModeloSimulado:
    """Hace de modelo sin red ni clave: usa la primera linea."""

    def generar(self, prompt):
        _, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [
            ln[2:] for ln in contexto.splitlines() if ln[:2] == "- "
        ]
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
