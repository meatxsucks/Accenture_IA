import time


def consultar(pregunta):
    """Simulacro del servicio de puntualidad, sin modelo ni red."""
    time.sleep(0.01)
    if "506" in pregunta:
        return {
            "respuesta": "El servicio 506 cumplio el 80.0 % de las salidas "
            "programadas en la punta manana.",
            "fuentes": ["programa_operacion", "posiciones"],
        }
    return {
        "respuesta": "No encuentro ese servicio en el catalogo.",
        "fuentes": [],
    }


PREGUNTA = "Cual fue el cumplimiento del servicio 506 en la punta manana?"


def ca_01():
    r = consultar(PREGUNTA)
    return set(r) == {"respuesta", "fuentes"}, f"campos: {sorted(r)}"


def ca_02():
    r = consultar(PREGUNTA)
    ok = "programa_operacion" in r["fuentes"] and "%" in r["respuesta"]
    return ok, f"fuentes: {r['fuentes']}"


def ca_03():
    r = consultar("Cual fue el cumplimiento del servicio X99?")
    ok = r["fuentes"] == [] and r["respuesta"].startswith("No encuentro")
    return ok, f"fuentes: {r['fuentes']}"


def ca_07():
    tiempos = []
    for _ in range(10):
        inicio = time.perf_counter()
        consultar(PREGUNTA)
        tiempos.append(time.perf_counter() - inicio)
    rapidas = sum(1 for t in tiempos if t < 8)
    return rapidas >= 9, f"{rapidas} de 10 en menos de 8 s"


CRITERIOS = [
    ("CA-01", "RF-01", "respuesta JSON con respuesta y fuentes", ca_01),
    ("CA-02", "RF-02", "fuente programa_operacion y un porcentaje", ca_02),
    ("CA-03", "RF-02", "servicio inexistente: no inventa", ca_03),
    ("CA-07", "RNF-01", "9 de 10 consultas en menos de 8 s", ca_07),
]


def ejecutar(criterios):
    fallidos = 0
    for id_, cubre, descripcion, prueba in criterios:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} ({cubre}) {descripcion} -> {evidencia}")
        fallidos += 0 if ok else 1
    cumplidos = len(criterios) - fallidos
    print(f"\n{cumplidos} de {len(criterios)} criterios cumplidos")


if __name__ == "__main__":
    ejecutar(CRITERIOS)
