LARGA = "a" * 600
PREGUNTA = "Cual fue el cumplimiento del servicio 506 en la punta manana?"

CASOS = [
    {"id": "V-01", "descripcion": "CA-01/CA-02: consulta con fuente y porcentaje",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": PREGUNTA},
     "estado": 200, "contiene": "programa_operacion"},
    {"id": "V-02", "descripcion": "CA-03: servicio que no esta en el catalogo",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "Cual fue el cumplimiento del servicio X99?"},
     "estado": 200, "contiene": '"fuentes":[]'},
    {"id": "V-03", "descripcion": "CA-04: cumplimiento del 506 ida en punta manana",
     "metodo": "GET",
     "ruta": "/servicios/506/cumplimiento?sentido=ida&franja=punta_manana",
     "estado": 200, "contiene": "80.0"},
    {"id": "V-04", "descripcion": "comprobacion de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": "ok"},
    {"id": "I-01", "descripcion": "falta el campo pregunta",
     "metodo": "POST", "ruta": "/consultas", "json": {},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "pregunta vacia",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "pregunta de 600 caracteres",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta con tipo incorrecto",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON valido",
     "metodo": "POST", "ruta": "/consultas", "contenido": '{"pregunta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "codigo de servicio mal formado",
     "metodo": "GET", "ruta": "/servicios/506-ida/cumplimiento",
     "estado": 422, "contiene": "codigo"},
    {"id": "I-08", "descripcion": "sentido que no existe",
     "metodo": "GET", "ruta": "/servicios/506/cumplimiento?sentido=norte",
     "estado": 422, "contiene": "sentido"},
    {"id": "I-09", "descripcion": "CA-05: servicio sin datos de cumplimiento",
     "metodo": "GET", "ruta": "/servicios/X99/cumplimiento",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-10", "descripcion": "metodo no permitido",
     "metodo": "GET", "ruta": "/consultas",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-11", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
