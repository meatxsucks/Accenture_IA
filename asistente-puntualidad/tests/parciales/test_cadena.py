from servicio.cadena import construir_prompt, ejecutar, recuperar

PREGUNTA = "El 506 de ida cumple en punta manana?"


class ModeloEspia:
    """Guarda el prompt que recibe y devuelve una respuesta fija."""

    def __init__(self):
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return "respuesta fija"


def test_recuperar_y_construir_prompt_se_entienden():
    prompt = construir_prompt(PREGUNTA, recuperar(PREGUNTA))
    assert "cumplio el 80.0 %" in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()
    ejecutar("Como anduvo el 210 en punta tarde?", modelo=espia)
    assert "Se observaron 9 de 12 salidas." in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    texto, fuentes = ejecutar(PREGUNTA)
    assert texto == (
        "El servicio 506 (ida, punta_manana) cumplio el 80.0 % "
        "de las salidas programadas. Se observaron 8 de 10 salidas."
    )
    assert fuentes == ["programa_operacion", "posiciones"]
