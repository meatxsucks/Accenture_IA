from cprint import cprint
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_openrouter import ChatOpenRouter

from cadena_enrutada import (
    construir_cadena_con_enrutamiento,
    construir_paso_clasificacion,
    plantilla_elogio,
    plantilla_pregunta,
    plantilla_queja,
    plantilla_sugerencia,
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

respuesta_generica = RunnableLambda(
    lambda x: (
        "Gracias por tu mensaje. Un miembro de nuestro "
        "equipo te va a responder pronto."
    )
)

def construir_cadena_segura(plantilla, modelo, modelo_respaldo):
    """Modelo principal; si falla, el de respaldo; si también falla, respuesta genérica."""
    principal = plantilla | modelo | StrOutputParser()
    respaldo = plantilla | modelo_respaldo | StrOutputParser()
    return principal.with_fallbacks([respaldo, respuesta_generica]
        )
def construir_cadena_queja_segura(cadena_queja):
    return cadena_queja.with_fallbacks([respuesta_generica])

def procesar_mensaje_seguro(cadena, mensaje):
    try:
        return cadena.invoke({"mensaje": mensaje})
    except Exception as error:
        logger.error(f"Error procesando mensaje: {error}")
        return (
            "No pudimos procesar tu mensaje en este momento. "
            "Intenta de nuevo más tarde."
        )

def fallar_a_proposito(x):
    raise Exception("Error de red simulado")



if __name__ == "__main__":
    load_dotenv()
    modelo = ChatGoogleGenerativeAI(model="gemini-3.8-flash", timeout=10, max_retries=1)
    modelo_respaldo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")

    cadena_doble_rota = RunnableLambda(fallar_a_proposito).with_fallbacks(
        [RunnableLambda(fallar_a_proposito), respuesta_generica]
    )
    cprint.info(cadena_doble_rota.invoke({"mensaje": "la app se cierra sola"}))

    def rama(plantilla):
        return RunnablePassthrough.assign(
            respuesta=construir_cadena_segura(plantilla, modelo, modelo_respaldo)
        )
    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=construir_paso_clasificacion(modelo_respaldo),
        cadena_queja=rama(plantilla_queja),
        cadena_sugerencia=rama(plantilla_sugerencia),
        cadena_pregunta=rama(plantilla_pregunta),
        cadena_elogio=rama(plantilla_elogio),
    )
    resultado = procesar_mensaje_seguro(cadena, "Pueden aplicar una fuente más grande?")
    if isinstance(resultado, dict):
        cprint.info("Clasificación:", resultado["categoria"])
        cprint.info("Respuesta:", resultado["respuesta"])
    else:
        cprint.fatal(resultado)
