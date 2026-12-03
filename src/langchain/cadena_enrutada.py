from dotenv import load_dotenv
#from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openrouter import ChatOpenRouter
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import (
    RunnableBranch,
    RunnablePassthrough,
)
from langchain_core.runnables import RunnableLambda



plantilla_clasificacion = PromptTemplate.from_template(
    "Clasifica el siguiente mensaje de soporte en una sola "
    "palabra: pregunta, queja, sugerencia o elogio. Responde solo "
    "con esa palabra.\n\n{mensaje}"
)
plantilla_pregunta = PromptTemplate.from_template(
    "Responde esta pregunta técnica con precisión:\n\n{mensaje}"
)
plantilla_queja = PromptTemplate.from_template(
    "Responde a esta queja con empatía, reconociendo el "
    "problema antes de ofrecer una solución:\n\n{mensaje}"
)
plantilla_sugerencia = PromptTemplate.from_template(
    "Agradece esta sugerencia y explica cómo se evaluará "
    "dentro del producto:\n\n{mensaje}"
)
plantilla_elogio = PromptTemplate.from_template(
    "Agradece este elogio y explica cómo se valorará "
    "dentro del producto:\n\n{mensaje}"
)


load_dotenv()

def construir_paso_clasificacion(modelo):
    return (
        plantilla_clasificacion
        | modelo
        | StrOutputParser()
        | (lambda texto: texto.strip().lower())
    )

def construir_cadena_con_enrutamiento(
    paso_clasificacion,
    cadena_queja=None,
    cadena_sugerencia=None,
    cadena_pregunta=None,
    cadena_elogio=None,
):
    cadena_queja = cadena_queja or RunnablePassthrough()
    cadena_sugerencia = cadena_sugerencia or RunnablePassthrough()
    cadena_pregunta = cadena_pregunta or RunnablePassthrough()
    cadena_elogio = cadena_elogio or RunnablePassthrough()
    bifurcacion = RunnableBranch(
        (lambda x: x["categoria"] == "queja", cadena_queja),
        (lambda x: x["categoria"] == "sugerencia", cadena_sugerencia),
        (lambda x: x["categoria"] == "elogio", cadena_elogio),
        cadena_pregunta,
    )
    return (
        RunnablePassthrough.assign(categoria=paso_clasificacion)
        | bifurcacion
    )



if __name__ == "__main__":
    load_dotenv()
    modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")
   #modelo = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite") 

    def rama(plantilla):
        return RunnablePassthrough.assign(respuesta=plantilla | modelo | StrOutputParser())

    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=construir_paso_clasificacion(modelo),
        cadena_queja=rama(plantilla_queja),
        cadena_sugerencia=rama(plantilla_sugerencia),
        cadena_pregunta=rama(plantilla_pregunta),
        cadena_elogio=rama(plantilla_elogio),
    )

    resultado1 = cadena.invoke(
        {"mensaje": "La app se cierra cada vez que subo una foto."}
    )

    resultado2 = cadena.invoke(
        {"mensaje": "¿Cómo cambio mi contraseña?"}
    )
    resultado3 = cadena.invoke(
        {"mensaje": "Estaría bueno que la app tuviera modo oscuro."}
    )

    resultado4 = cadena.invoke(
            {"mensaje": "Estoy muy contento de la app sigan así."}
        )
    
    print("Respuesta 1:")
    print("Clasificación:", resultado1["categoria"])
    print("Respuesta:", resultado1["respuesta"])
    print("********************************")
    print("Respuesta 2:")
    print("Clasificación:", resultado2["categoria"])
    print("Respuesta:", resultado2["respuesta"])
    print("********************************")
    print("Respuesta 3:")
    print("Clasificación:", resultado3["categoria"])
    print("Respuesta:", resultado3["respuesta"])
    print("********************************")
    print("Respuesta 4:")
    print("Clasificación:", resultado4["categoria"])
    print("Respuesta:", resultado4["respuesta"])
    print("********************************")
