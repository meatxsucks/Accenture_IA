"""Registro de la prueba de transferencia.

Sin companero disponible, el autor la simula: sigue solo el README y
docs/api.md como alguien que no conoce el proyecto. Las respuestas del
servicio son reales; los minutos de cada pasada son estimados.
Aqui se anota lo que paso, no lo que se quiso decir.
"""

LECTOR = (
    "Simulada por el autor, sin companero disponible, en macOS; "
    "solo README y docs/api.md, minutos estimados"
)
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {"numero": 1, "minutos": 35, "preguntas_al_autor": 2,
     "llego_a_respuesta": True},
    {"numero": 2, "minutos": 18, "preguntas_al_autor": 0,
     "llego_a_respuesta": True},
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "docs/api.md mostraba el 210 como servicio sin "
        "datos y el README decia que solo existe el 506, pero "
        "\"Como le fue al 210 en la punta tarde?\" respondio 75.0 %.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Tabla de datos que existen en docs/api.md, "
        "generada desde los datos del servicio, y el README corregido.",
        "verificacion": ("docs/api.md", "Datos que existen"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "poner en marcha",
        "que_paso": "Con OPENROUTER_API_KEY en la terminal, /salud dijo "
        "modelo configurado y las respuestas seguian siendo las del "
        "modelo simulado.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Tabla con el significado de los campos de /salud.",
        "verificacion": ("docs/api.md", "Campos de la respuesta"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "Los ejemplos solo traian curl con el cuerpo JSON "
        "entre comillas simples, que Windows PowerShell no acepta.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": "Un ejemplo en Python, de una linea, junto a cada "
        "curl.",
        "verificacion": ("docs/api.md", "En Windows PowerShell"),
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "pasada": 1,
        "momento": "probar un error",
        "que_paso": "Pidio ignorar las instrucciones y recibio 200 con "
        "\"No puedo atender esa solicitud.\". docs/api.md no mostraba "
        "ese caso.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "El rechazo por seguridad se muestra con el "
        "ejemplo E-08.",
        "verificacion": ("docs/api.md", "E-99"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto \"Cumplio el 506 ayer?\" y \"el lunes 3 "
        "de marzo\" y recibio el mismo 80.0 %: la fecha no se usa.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitacion: los datos son un solo "
        "periodo sintetico y la pregunta no filtra por fecha.",
        "ref": "pendiente",
        "estado": "declarada",
    },
    {
        "id": "T-06",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto por el 506 en la punta tarde y recibio "
        "\"No encuentro ese servicio o no tiene datos en esa franja.\": "
        "no supo si fallaba el servicio o la franja.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitacion: el mensaje no distingue "
        "un servicio inexistente de una franja sin datos.",
        "ref": "LIM-03",
        "estado": "declarada",
    },
]
