from servicio.cadena import construir_prompt

CUMPLIMIENTO = {"fuente": "programa_operacion", "texto": "El 506 cumplio el 80.0 %."}
SALIDAS = {"fuente": "posiciones", "texto": "Se observaron 8 de 10 salidas."}


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    prompt = construir_prompt("Cumple el 506?", [CUMPLIMIENTO])
    assert "Pregunta: Cumple el 506?" in prompt
    assert "El 506 cumplio el 80.0 %." in prompt


def test_varios_fragmentos_van_uno_por_linea():
    prompt = construir_prompt("Cumple el 506?", [CUMPLIMIENTO, SALIDAS])
    assert (
        "Contexto:\n- El 506 cumplio el 80.0 %.\n"
        "- Se observaron 8 de 10 salidas.\n"
    ) in prompt


def test_sin_fragmentos_el_contexto_queda_vacio():
    assert "Contexto:\n\nPregunta: Cumple el X99?" in construir_prompt(
        "Cumple el X99?", []
    )


def test_contrato_el_prompt_es_un_texto():
    for fragmentos in ([], [CUMPLIMIENTO], [CUMPLIMIENTO, SALIDAS]):
        assert isinstance(construir_prompt("Cumple el 506?", fragmentos), str)
