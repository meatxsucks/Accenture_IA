from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app)
PREGUNTA = "¿Cuál fue el cumplimiento del servicio 506 en la punta mañana?"


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in ("Consulta", "Respuesta", "Cumplimiento")
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


def ca_01():
    r = cliente.post("/consultas", json={"pregunta": PREGUNTA})
    ok = r.status_code == 200 and set(r.json()) == {"respuesta", "fuentes"}
    return ok, f"estado {r.status_code}, campos {sorted(r.json())}"


def ca_02():
    datos = cliente.post("/consultas", json={"pregunta": PREGUNTA}).json()
    ok = "programa_operacion" in datos["fuentes"] and "%" in datos["respuesta"]
    return ok, f"fuentes: {datos['fuentes']}"


def ca_03():
    datos = cliente.post(
        "/consultas",
        json={"pregunta": "¿Cuál fue el cumplimiento del servicio X99?"},
    ).json()
    ok = datos["fuentes"] == [] and datos["respuesta"].startswith("No encuentro")
    return ok, f"fuentes: {datos['fuentes']}"


def ca_04():
    r = cliente.get(
        "/servicios/506/cumplimiento",
        params={"sentido": "ida", "franja": "punta_manana"},
    )
    return r.json()["porcentaje"] == 80.0, f"porcentaje: {r.json()['porcentaje']}"


def ca_05():
    r = cliente.get("/servicios/X99/cumplimiento")
    ok = r.status_code == 404 and r.json()["codigo"] == "no_encontrado"
    return ok, f"estado {r.status_code}, codigo {r.json()['codigo']}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "respuesta con respuesta y fuentes", ca_01),
    ("CA-02", "fuente programa_operacion y un porcentaje", ca_02),
    ("CA-03", "servicio inexistente: no inventa", ca_03),
    ("CA-04", "cumplimiento del 506 ida en punta manana", ca_04),
    ("CA-05", "servicio inexistente: 404 no_encontrado", ca_05),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
