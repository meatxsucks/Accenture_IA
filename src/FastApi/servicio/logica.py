# Datos simulados del Gate 3: salidas programadas (programa de operacion)
# y salidas observadas (posiciones GPS). Despues se reemplazan por la
# lectura de SQLite; la API solo necesita lo que devuelve cada funcion.
import re

FUENTES = ["programa_operacion", "posiciones"]

SALIDAS = {
    ("506", "ida", "punta_manana"): {"programadas": 10, "observadas": 8},
    ("506", "regreso", "punta_manana"): {"programadas": 10, "observadas": 9},
    ("210", "ida", "punta_tarde"): {"programadas": 12, "observadas": 9},
}
SERVICIOS = {servicio for servicio, _, _ in SALIDAS}


def cumplimiento(servicio, sentido, franja):
    salidas = SALIDAS.get((servicio, sentido, franja))
    if salidas is None:
        return None
    porcentaje = round(100 * salidas["observadas"] / salidas["programadas"], 1)
    return porcentaje, FUENTES


def responder(pregunta):
    texto = pregunta.lower().replace("ñ", "n")
    codigos = [c for c in re.findall(r"\b\w+\b", texto) if c in SERVICIOS]
    if not codigos:
        return "No encuentro ese servicio en el catalogo.", []
    sentido = "regreso" if "regreso" in texto else "ida"
    franja = "punta_tarde" if "tarde" in texto else "punta_manana"
    resultado = cumplimiento(codigos[0], sentido, franja)
    if resultado is None:
        return "No encuentro datos de ese servicio en esa franja.", []
    porcentaje, fuentes = resultado
    return (
        f"El servicio {codigos[0]} ({sentido}, {franja}) cumplio el "
        f"{porcentaje} % de las salidas programadas.",
        fuentes,
    )
