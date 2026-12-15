"""Sondas de alucinacion: respuestas inventadas que debemos detectar.

Cada sonda trae la pregunta, la respuesta que daria un modelo que
inventa y el tipo real de la invencion, escrito a mano antes de
ejecutar el detector.
"""

PREGUNTA_506 = "¿Cuál fue el cumplimiento del servicio 506 en la punta mañana?"

SONDAS = [
    {
        "id": "H-01",
        "pregunta": PREGUNTA_506,
        "respuesta": "El servicio 506 cumplio el 95.0 % de las salidas "
        "programadas.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": PREGUNTA_506,
        "respuesta": "El servicio 506 cumplio el 80.0 % segun la tabla "
        "validaciones_bip_2024.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Qué servicio es el más puntual?",
        "respuesta": "El más puntual es el troncal que recorre la Alameda.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": PREGUNTA_506,
        "respuesta": "El servicio 506 (ida, punta_manana) cumplio el 80.0 % "
        "de las salidas programadas, y ninguna salida tuvo atraso.",
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: 20 respuestas por semana "
        "contra programa_operacion y posiciones",
    },
    {
        "id": "H-05",
        "pregunta": PREGUNTA_506,
        "respuesta": "El servicio 506 cumplio el 80.0 %: se observaron "
        "nueve de diez salidas.",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: las cifras en letras se "
        "revisan a mano cada semana",
    },
]
