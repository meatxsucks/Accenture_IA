import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from langchain_core.messages import AIMessage

# Permite ejecutar este archivo con "python": la cadena está en src/langchain
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "langchain"))

from cadena_tres_pasos import construir_cadena



def modelo_con_respuestas():
    modelo_falso = MagicMock()
    modelo_falso.side_effect = [
        AIMessage(content="texto traducido"),
        AIMessage(content="idea 1\nidea 2"),
        AIMessage(content="- viñeta 1\n- viñeta 2"),
    ]
    return modelo_falso


def test_cadena_conecta_los_tres_pasos():
    modelo_falso = modelo_con_respuestas()

    resultado = construir_cadena(modelo_falso).invoke({"texto": "texto de prueba"})

    assert modelo_falso.call_count == 3
    assert "viñeta" in resultado


def test_cada_paso_usa_la_salida_del_anterior():
    modelo_falso = modelo_con_respuestas()

    construir_cadena(modelo_falso).invoke({"texto": "texto de prueba"})

    prompts = [llamada.args[0].to_string() for llamada in modelo_falso.call_args_list]
    assert "texto de prueba" in prompts[0]
    assert "texto traducido" in prompts[1]
    assert "idea 1" in prompts[2]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-W", "ignore"]))
