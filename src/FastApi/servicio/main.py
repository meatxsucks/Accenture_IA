from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Consulta, Cumplimiento, Respuesta

app = FastAPI(
    title="Asistente de puntualidad del transporte",
    version="0.1.0",
    description="Responde si los buses cumplen la frecuencia programada, con sus fuentes.",
)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    return {"estado": "ok"}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Preguntar por la puntualidad de un servicio",
)
def consultar(consulta: Consulta):
    """Devuelve la respuesta y las tablas que la respaldan."""
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)


@app.get(
    "/servicios/{codigo}/cumplimiento",
    response_model=Cumplimiento,
    tags=["servicios"],
    summary="Cumplimiento de frecuencia de un servicio",
)
def consultar_cumplimiento(codigo: str, sentido: str = "ida", franja: str = "punta_manana"):
    """Porcentaje de salidas observadas sobre las programadas en la franja."""
    porcentaje, fuentes = logica.cumplimiento(codigo, sentido, franja)
    return Cumplimiento(servicio=codigo, sentido=sentido, franja=franja, porcentaje=porcentaje, fuentes=fuentes)
