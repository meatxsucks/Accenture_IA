from servicio.cadena import SIN_INFORMACION, ModeloSimulado

CON_CONTEXTO = (
    "Contexto:\n- El 506 cumplio el 80.0 %.\n"
    "- Se observaron 8 de 10 salidas.\nPregunta: Cumple el 506?"
)
SIN_CONTEXTO = "Contexto:\n\nPregunta: Cumple el X99?"


def test_responde_con_la_primera_linea_del_contexto():
    assert ModeloSimulado().generar(CON_CONTEXTO) == "El 506 cumplio el 80.0 %."


def test_sin_contexto_dice_que_no_encuentra():
    assert ModeloSimulado().generar(SIN_CONTEXTO) == SIN_INFORMACION


def test_contrato_la_respuesta_es_un_texto():
    for prompt in (CON_CONTEXTO, SIN_CONTEXTO):
        assert isinstance(ModeloSimulado().generar(prompt), str)


def test_con_la_instruccion_de_todo_el_contexto_junta_las_lineas():
    prompt = "Usa todo el contexto.\n" + CON_CONTEXTO
    assert ModeloSimulado().generar(prompt) == (
        "El 506 cumplio el 80.0 %. Se observaron 8 de 10 salidas."
    )
