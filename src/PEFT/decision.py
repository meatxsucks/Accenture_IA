# Bloque 30: decision fundamentada de estrategia de personalizacion.
# Caso: asistente conversacional de una tienda de mejoramiento del hogar con 5 especialistas.
import os

SALIDA = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "decision_personalizacion.md")


def titulo(texto):
    print("\n" + "=" * 65)
    print(texto)
    print("=" * 65)


# Paso 1: el metodo de la leccion
def recomendar_estrategia(respuestas):
    puntos = {"RAG": 0, "Fine-tuning completo": 0, "PEFT": 0}
    if respuestas["informacion_cambia_seguido"]:
        puntos["RAG"] += 3
    if respuestas["problema_de_formato_o_tono"]:
        puntos["PEFT"] += 2
        puntos["Fine-tuning completo"] += 1
    if respuestas["dataset_grande_y_de_calidad"]:
        puntos["Fine-tuning completo"] += 2
        puntos["PEFT"] += 1
    if respuestas["presupuesto_limitado_o_iterar_rapido"]:
        puntos["RAG"] += 2
        puntos["PEFT"] += 1
    if respuestas["necesita_multiples_variantes"]:
        puntos["PEFT"] += 2
    maximo = max(puntos.values())
    candidatas = [t for t, p in puntos.items() if p == maximo]
    return puntos, candidatas


respuestas_mi_caso = {
    # El catalogo rota cada mes: productos nuevos y otros que salen (ver tienda/especialistas/*.md)
    "informacion_cambia_seguido": True,
    # medir_formato.py: DeepSeek fallo 1 de 20 mensajes, bajo el umbral de 3 de 20
    "problema_de_formato_o_tono": False,
    # Solo 24 ejemplos etiquetados (laboratorio_dataset.py), bajo el minimo de 200
    "dataset_grande_y_de_calidad": False,
    # Ni la API de Gemini ni DeepSeek/OpenRouter permiten tuning con mis llaves
    "presupuesto_limitado_o_iterar_rapido": True,
    # 5 especialistas con rol, tono y alcance distintos
    "necesita_multiples_variantes": True,
}


# Paso 2: esqueleto del documento (secciones 3 y 4 se completan a mano)
def generar_esqueleto_decision(problema, puntos, candidatas, ruta):
    lineas = ["# Decision de personalizacion", "", "## 1. El problema", problema, "",
              "## 2. Resultado del metodo de decision"]
    for tecnica, p in sorted(puntos.items(), key=lambda x: -x[1]):
        lineas.append(f"- {tecnica}: {p} puntos")
    lineas.append("")
    if len(candidatas) > 1:
        lineas.append(f"**Empate entre: {', '.join(candidatas)}**")
    else:
        lineas.append(f"**Recomendacion: {candidatas[0]}**")
    lineas += ["", "## 3. Tecnica elegida y por que", "(completar)", "",
               "## 4. Que necesitaras para ejecutarla", "(completar)", ""]
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))


if __name__ == "__main__":
    titulo("PASO 1: el metodo corre sobre mi caso")
    puntos, candidatas = recomendar_estrategia(respuestas_mi_caso)
    print(puntos)
    print("candidatas:", candidatas)

    # no pisa el documento si ya lo completaste a mano
    if not os.path.exists(SALIDA):
        generar_esqueleto_decision(
            "Un asistente conversacional de una tienda de mejoramiento del hogar actua como 5 "
            "especialistas (construccion, electricidad, bano, pinturas, jardin). Debe responder "
            "con el catalogo vigente, que rota cada mes, mantener separado el conocimiento de cada "
            "especialidad y seguir el hilo de la conversacion cuando un problema toca otra especialidad.",
            puntos, candidatas, SALIDA)

    titulo("PASO 2: $ cat decision_personalizacion.md")
    with open(SALIDA, encoding="utf-8") as f:
        print(f.read())
