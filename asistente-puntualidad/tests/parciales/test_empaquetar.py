from servicio.cadena import empaquetar

PROGRAMA = {"fuente": "programa_operacion", "texto": "El 506 cumplio el 80.0 %."}
POSICIONES = {"fuente": "posiciones", "texto": "Se observaron 8 de 10 salidas."}


def test_devuelve_el_texto_y_las_fuentes_en_orden():
    assert empaquetar("respuesta", [PROGRAMA, POSICIONES]) == (
        "respuesta",
        ["programa_operacion", "posiciones"],
    )


def test_no_repite_fuentes():
    _, fuentes = empaquetar("respuesta", [PROGRAMA, POSICIONES, PROGRAMA])
    assert fuentes == ["programa_operacion", "posiciones"]


def test_sin_fragmentos_no_hay_fuentes():
    assert empaquetar("respuesta", []) == ("respuesta", [])


def test_contrato_las_fuentes_son_una_lista_de_textos():
    _, fuentes = empaquetar("respuesta", [PROGRAMA, POSICIONES])
    assert isinstance(fuentes, list)
    assert all(isinstance(f, str) for f in fuentes)
