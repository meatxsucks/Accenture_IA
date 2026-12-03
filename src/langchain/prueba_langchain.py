from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI


load_dotenv()




plantilla = PromptTemplate.from_template(
    "Probabilidades de que {tenista_1} le gane a {tenista_2}"
    " en una superficie de {superficie}"
    " dame respuesta corta solo quién gana y un porcentaje de probabilidad"
)

prompt = plantilla.invoke(
    {
        "tenista_1": "Rafael Nadal",
        "tenista_2": "Roger Federer",
        "superficie": "arcilla"
    }
)

print(prompt.text)

modelo = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")                        
                                

respuesta = modelo.invoke(prompt)
#print(respuesta.content)

cadena_simple = plantilla | modelo

respuesta = cadena_simple.invoke(
    {
        "tenista_1": "Rafael Nadal",
        "tenista_2": "Roger Federer",
        "superficie": "arcilla"
    }
)
print(respuesta.text)

