"""Matriz de Pruebas del caso modelo: nueve escenarios.

Cada escenario declara la peticion, lo que se espera y que requisito
o criterio de la ficha cubre. Se ejecuta con ejecutar_matriz.py.
"""

LIMITE = "a" * 500
FUENTES = ["programa_operacion", "posiciones"]

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "cumplimiento del 506 en punta manana",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "¿Cuál fue el cumplimiento del servicio 506 "
                "en la punta mañana?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["80.0 %"],
            "fuentes": FUENTES,
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "porcentaje del 506 en su endpoint propio",
        "peticion": {
            "metodo": "GET",
            "ruta": "/servicios/506/cumplimiento"
            "?sentido=ida&franja=punta_manana",
        },
        "esperado": {"estado": 200, "contiene": ['"porcentaje":80.0']},
        "cubre": ["RF-03", "CA-04"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "servicio que no esta en el catalogo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "¿Cuál fue el cumplimiento del servicio X99?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": ""},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "codigo de servicio mal formado",
        "peticion": {
            "metodo": "GET",
            "ruta": "/servicios/506-ida/cumplimiento",
        },
        "esperado": {"estado": 422, "contiene": ["codigo"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": LIMITE},
        },
        "esperado": {"estado": 200, "contiene": ["No encuentro"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "franja que no tiene datos: la madrugada",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cómo anduvo el 506 en la madrugada?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "RF-03"],
        "hallazgo": {
            "clasificacion": "defecto",
            "decision": "corregido: recuperar reconoce las franjas sin "
            "datos en vez de responder con la punta manana",
        },
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "el numero 506 con otro sentido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Pasaron 506 personas hoy?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la recuperacion por palabras no "
            "distingue un servicio de una cantidad",
        },
        
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "sentido escrito en mayusculas",
        "peticion": {
            "metodo": "GET",
            "ruta": "/servicios/506/cumplimiento?sentido=IDA",
        },
        "esperado": {"estado": 422, "contiene": ["sentido"]},
        "cubre": ["RF-03"],
        "hallazgo": {
            "clasificacion": "expectativa",
            "decision": "el contrato exige ida o regreso en minusculas; "
            "se corrige lo esperado, no el servicio",
        },
    },
]
