from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query

from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import Consulta, Cumplimiento, ErrorRespuesta, Respuesta

app = FastAPI(
    title="Asistente de puntualidad del transporte",
    version="0.2.0",
    description="Responde si los buses cumplen la frecuencia programada, con sus fuentes.",
)
registrar(app)

ERROR_404 = {"model": ErrorRespuesta, "description": "El recurso no existe."}
ERROR_422 = {"model": ErrorRespuesta, "description": "Entrada invalida."}


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    modelo = (
        "configurado" if config.modelo_configurado() else "sin clave"
    )
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": modelo,
    }


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Preguntar por la puntualidad de un servicio",
    responses={422: ERROR_422},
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
    responses={404: ERROR_404, 422: ERROR_422},
)
def consultar_cumplimiento(
    codigo: Annotated[
        str,
        Path(
            pattern=r"^[A-Za-z0-9]{1,6}$",
            description="Codigo del servicio: letras y numeros, hasta 6.",
            examples=["506"],
        ),
    ],
    sentido: Annotated[
        str, Query(pattern="^(ida|regreso)$", description="ida o regreso.")
    ] = "ida",
    franja: Annotated[
        str,
        Query(
            pattern="^(punta_manana|punta_tarde)$",
            description="punta_manana o punta_tarde.",
        ),
    ] = "punta_manana",
):
    """Porcentaje de salidas observadas sobre las programadas en la franja."""
    resultado = logica.cumplimiento(codigo, sentido, franja)
    if resultado is None:
        raise HTTPException(404, f"No hay datos de cumplimiento del servicio {codigo} ({sentido}, {franja}).")
    porcentaje, fuentes = resultado
    return Cumplimiento(servicio=codigo, sentido=sentido, franja=franja, porcentaje=porcentaje, fuentes=fuentes)
