import logging
from servicio import cadena, respaldo

logger = logging.getLogger("servicio")

def cumplimiento(servicio, sentido, franja):
    return cadena.cumplimiento(servicio, sentido, franja)


def responder(pregunta):
    modelo = respaldo.elegir_modelo()
    texto, fuentes = cadena.ejecutar(pregunta, modelo)
    logger.info(
        "consulta atendida longitud=%d fuentes=%d",
        len(pregunta),
        len(fuentes),
    )
    return texto, fuentes