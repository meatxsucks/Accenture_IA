"""Ejemplos que ilustran la API. Se ejecutan al generar docs/api.md.

Cada ejemplo es una peticion real: la respuesta que aparece en la
documentacion es la que el servicio devuelve, no una que se escribio
a mano.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Una pregunta que los datos responden",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál fue el cumplimiento del servicio 506 en la punta mañana?"},
    },
    {
        "id": "E-03",
        "titulo": "Una pregunta legitima sin datos",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál fue el cumplimiento del 506 en la noche?"},
    },
    {
        "id": "E-04",
        "titulo": "Falta el campo pregunta",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"question": "cumplimiento del 506"},
    },
    {
        "id": "E-05",
        "titulo": "Un servicio con datos",
        "metodo": "GET",
        "ruta": "/servicios/506/cumplimiento",
    },
    {
        "id": "E-06",
        "titulo": "Un servicio sin datos",
        "metodo": "GET",
        "ruta": "/servicios/210/cumplimiento",
    },
    {
        "id": "E-07",
        "titulo": "Un codigo mal formado",
        "metodo": "GET",
        "ruta": "/servicios/506-A/cumplimiento",
    },
]
