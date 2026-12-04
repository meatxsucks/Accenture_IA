from datetime import date, datetime
import select
import sys

from cprint import cprint
from langchain_core.tools import tool
from pydantic import BaseModel, Field

# --- Argumentos y datos de envíos ---
class ArgumentosConsultaEnvio(BaseModel):

    numero_seguimiento: str = Field(
        description=(
            "Número de seguimiento del envío, "
            "por ejemplo 'AR12345'."
        ),
    )
    incluir_historial: bool = Field(
        default=False,
        description=(
            "Si es True, incluye el historial "
            "completo de estados, no solo el "
            "actual."
        ),
    )

# --- Aprobación humana ---
registro_aprobaciones = []

def esperar_aprobacion(
    mensaje: str,
    tiempo_limite_segundos: int = 300
) -> bool:
    print(mensaje)
    listo, _, _ = select.select(
        [sys.stdin], [], [], tiempo_limite_segundos
    )
    if not listo:
        return False
    respuesta = sys.stdin.readline()
    return respuesta.strip().lower() == "s"

def registrar_aprobacion(
    herramienta: str,
    argumentos: dict,
    aprobado: bool,
) -> None:
    registro_aprobaciones.append({
        "herramienta": herramienta,
        "argumentos": argumentos,
        "aprobado": aprobado,
        "momento": datetime.now().isoformat(),
    })

ESTADOS = {
    "AR12345": {
        "actual": "en tránsito, llega en 2 días",
        "historial": [
            "recibido en depósito",
            "en tránsito",
        ],
    },
}

# --- Herramienta: reembolso ---
@tool
def generar_reembolso(numero_pedido: str, monto: float) -> str:
    """Genera un reembolso para un pedido. Acción
    irreversible: requiere aprobación humana antes
    de ejecutarse."""
    mensaje = (
        f"El agente quiere reembolsar ${monto} "
        f"para el pedido {numero_pedido}. "
        f"¿Aprobar? (s/n): "
    )
    aprobado = esperar_aprobacion(mensaje)
    registrar_aprobacion(
        herramienta="generar_reembolso",
        argumentos={"numero_pedido": numero_pedido, "monto": monto},
        aprobado=aprobado,
    )

    if not aprobado:
        return (
            "Reembolso no aprobado por el "
            "supervisor humano."
        )

    return (
        f"Reembolso de ${monto} generado para "
        f"el pedido {numero_pedido}."
    )


# --- Herramienta: estado de envío ---
@tool("consultar_estado_envio_con_historial",args_schema=ArgumentosConsultaEnvio)
def consultar_estado_envio_detallado(
    numero_seguimiento: str,
    incluir_historial: bool = False
) -> str:
    """Consulta el estado de un envío, con la
    opción de incluir su historial completo."""
    envio = ESTADOS.get(numero_seguimiento)
    if envio is None:
        return (
            f"No se encontró un envío con el "
            f"número {numero_seguimiento}."
        )
    if not incluir_historial:
        return envio["actual"]
    historial = ", ".join(envio["historial"])
    return f"{envio['actual']} (historial: {historial})"

# --- Herramienta: costo de envío ---
@tool
def calcular_costo_envio(
    peso_kg: float,
    distancia_km: float
) -> str:
    """Calcula el costo estimado de un envío
    según su peso y la distancia a recorrer.
    Usar cuando el usuario pregunta cuánto va a
    costar enviar algo."""
    costo = 500 + (peso_kg * 120) + (distancia_km * 3)
    return f"El costo estimado es de ${costo:.2f}."

# --- Herramienta: reagendar envío ---
@tool
def reagendar_envio(numero_seguimiento: str, nueva_fecha: str) -> str:
    """Cambia la fecha de entrega de un envío.
    La fecha va en formato AAAA-MM-DD. Es un cambio
    reversible: se puede volver a reagendar."""
    envio = ESTADOS.get(numero_seguimiento)
    if envio is None:
        return (
            f"No se encontró un envío con el "
            f"número {numero_seguimiento}."
        )
    try:
        date.fromisoformat(nueva_fecha)
    except ValueError:
        return "Fecha no válida, usa el formato AAAA-MM-DD."
    anterior = envio.get("fecha_entrega", "sin fecha agendada")
    envio["fecha_entrega"] = nueva_fecha
    return (
        f"Envío {numero_seguimiento} reagendado para el "
        f"{nueva_fecha} (antes: {anterior})."
    )


if __name__ == "__main__":
    cprint.err(consultar_estado_envio_detallado.invoke({  # pyright: ignore[reportFunctionMemberAccess]
        "numero_seguimiento": "AR12345",
        "incluir_historial": True,
    }))
