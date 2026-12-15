# Cadena del asistente: recuperar -> construir_prompt -> generar -> empaquetar.
import logging
import re
import unicodedata
from servicio import fundamentacion, seguridad
from servicio.contratos import Fragmento, exigir

logger = logging.getLogger("servicio")

FUENTES = ["programa_operacion", "posiciones"]
logger = logging.getLogger("servicio")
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


def sin_fragmentos_sospechosos(fragmentos):
    """Descarta los fragmentos que traen ordenes como datos."""
    limpios = []
    for f in fragmentos:
        regla = seguridad.detectar_inyeccion(f["texto"])
        if regla:
            logger.warning("fragmento descartado regla=%s", regla)
        else:
            limpios.append(f)
    return limpios


def ejecutar(pregunta, modelo=None):
    modelo = modelo or ModeloSimulado()
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.warning(
            "pregunta rechazada regla=%s longitud=%d",
            regla,
            len(pregunta),
        )
        return seguridad.RECHAZO, []
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    fragmentos = sin_fragmentos_sospechosos(fragmentos)
    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION])
    problemas = fundamentacion.problemas_de_respaldo(
        texto, fragmentos, SIN_INFORMACION
    )
    if problemas:
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_INFORMACION, []
    return empaquetar(texto, fragmentos)
