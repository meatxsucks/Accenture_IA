# Manda 20 mensajes reales a DeepSeek SIN catalogo y SIN prompt por especialidad (el modelo
# tal cual) y cuenta cuantas respuestas no cumplen los criterios. Umbral: 3 de 20 o mas.
import json
import os

from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter

load_dotenv()

CARPETA = os.path.join(os.path.dirname(__file__), "tienda")
ESPECIALIDADES = ["construccion", "electricidad", "bano", "pinturas", "jardin"]

PROMPT_BASE = f"""Eres el asistente de una tienda de mejoramiento del hogar con 5 especialistas:
{", ".join(ESPECIALIDADES)}. Responde SOLO con un JSON con dos claves:
"especialidad" (una de las 5, exactamente como esta escrita) y "respuesta" (tu consejo al cliente).

Mensaje del cliente: {{mensaje}}"""


def titulo(texto):
    print("\n" + "=" * 65)
    print(texto)
    print("=" * 65)


def revisar(texto, esperada):
    """Lista fija de criterios: devuelve los que la respuesta NO cumple."""
    limpio = texto.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        salida = json.loads(limpio)
    except json.JSONDecodeError:
        return ["no es JSON valido"]
    fallas = []
    if not {"especialidad", "respuesta"} <= salida.keys():
        fallas.append("faltan claves")
    if salida.get("especialidad") not in ESPECIALIDADES:
        fallas.append(f"especialidad inventada: {salida.get('especialidad')!r}")
    elif salida["especialidad"] != esperada:
        fallas.append(f"especialidad equivocada: {salida['especialidad']} (esperada {esperada})")
    return fallas


if __name__ == "__main__":
    with open(os.path.join(CARPETA, "mensajes_prueba.json"), encoding="utf-8") as f:
        casos = json.load(f)

    modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")

    titulo(f"PASO 1: {len(casos)} mensajes al modelo sin catalogo ni especialistas")
    resultados = []
    for caso in casos:
        texto = modelo.invoke(PROMPT_BASE.format(mensaje=caso["mensaje"])).content
        fallas = revisar(texto, caso["especialidad"])
        resultados.append({**caso, "respuesta_modelo": texto, "fallas": fallas})
        marca = "OK   " if not fallas else "FALLA"
        print(f"{marca} {caso['mensaje']:<80} {'; '.join(fallas)}")

    titulo("PASO 2: conteo contra el umbral de la tabla (3 de 20)")
    incumplen = sum(1 for r in resultados if r["fallas"])
    print(f"{incumplen} de {len(resultados)} respuestas no cumplen ({incumplen / len(resultados):.0%})")
    print("problema_de_formato_o_tono =", incumplen >= 3)

    salida = os.path.join(CARPETA, "resultados_formato.json")
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    print(f"\nDetalle guardado en {salida}")
