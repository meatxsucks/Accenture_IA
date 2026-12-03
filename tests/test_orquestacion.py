import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "langchain"))

from cadena_enrutada import (
    construir_cadena_con_enrutamiento,
    construir_paso_clasificacion,
)

from manejo_errores import construir_cadena_queja_segura, procesar_mensaje_seguro


def test_enrutamiento_va_a_cadena_queja():
    clasificacion_falsa = MagicMock()
    clasificacion_falsa.return_value = "queja"
    cadena_queja_falsa = MagicMock()
    cadena_queja_falsa.return_value = "respuesta de queja"

    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=clasificacion_falsa,
        cadena_queja=cadena_queja_falsa,
    )
    resultado = cadena.invoke({"mensaje": "esto no funciona nunca"})
 
    assert cadena_queja_falsa.called
    assert resultado == "respuesta de queja"

def test_enrutamiento_va_a_cadena_pregunta():
    clasificacion_falsa = MagicMock()
    clasificacion_falsa.return_value = "pregunta"
    cadena_pregunta_falsa = MagicMock()
    cadena_pregunta_falsa.return_value = "respuesta de pregunta"
 
    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=clasificacion_falsa,
        cadena_pregunta=cadena_pregunta_falsa,
    )
    resultado = cadena.invoke(
        {"mensaje": "¿cómo cambio mi contraseña?"}
    )
 
    assert cadena_pregunta_falsa.called
    assert resultado == "respuesta de pregunta"

def test_enrutamiento_va_a_cadena_sugerencia():
    clasificacion_falsa = MagicMock()
    clasificacion_falsa.return_value = "sugerencia"
    cadena_sugerencia_falsa = MagicMock()
    cadena_sugerencia_falsa.return_value = "respuesta de sugerencia"

    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=clasificacion_falsa,
        cadena_sugerencia=cadena_sugerencia_falsa,
    )
    resultado = cadena.invoke(
        {"mensaje": "¿cómo cambio mi contraseña?"}
    )

    assert cadena_sugerencia_falsa.called
    assert resultado == "respuesta de sugerencia"

def test_enrutamiento_va_a_cadena_elogio():
    clasificacion_falsa = MagicMock()
    clasificacion_falsa.return_value = "elogio"
    cadena_elogio_falsa = MagicMock()
    cadena_elogio_falsa.return_value = "respuesta de elogio"

    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=clasificacion_falsa,
        cadena_elogio=cadena_elogio_falsa,
    )
    resultado = cadena.invoke(
        {"mensaje": "¿cómo cambio mi contraseña?"}
    )

    assert cadena_elogio_falsa.called
    assert resultado == "respuesta de elogio"

def test_enrutamiento_va_a_cadena_default():
    clasificacion_falsa = MagicMock()
    clasificacion_falsa.return_value = "desconocido"
    cadena_default_falsa = MagicMock()
    cadena_default_falsa.return_value = "respuesta por defecto"

    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=clasificacion_falsa,
        cadena_pregunta=cadena_default_falsa,
    )
    resultado = cadena.invoke(
        {"mensaje": "¿cómo cambio mi contraseña?"}
    )

    assert cadena_default_falsa.called
    assert resultado == "respuesta por defecto"

def test_clasificacion_normaliza_antes_de_comparar():
    modelo_falso = MagicMock()
    modelo_falso.return_value = AIMessage(content=" Queja \n")
 
    resultado = construir_paso_clasificacion(modelo_falso).invoke(
        {"mensaje": "algo salió mal"}
    )
 
    assert resultado == "queja"

def test_cadena_queja_usa_fallback_ante_fallo_del_modelo():
    def fallar_a_proposito(x):
        raise ConnectionError("simulado")

    cadena_queja_segura = construir_cadena_queja_segura(
        RunnableLambda(fallar_a_proposito)
    )
    resultado = cadena_queja_segura.invoke({"mensaje": "esto no funciona"})

    assert "equipo" in resultado.lower()

def test_procesar_mensaje_seguro_no_propaga_excepciones():
    clasificacion_falsa = MagicMock()
    clasificacion_falsa.side_effect = ConnectionError("simulado")

    cadena_falsa = construir_cadena_con_enrutamiento(
        paso_clasificacion=clasificacion_falsa,
    )
    resultado = procesar_mensaje_seguro(cadena_falsa, "mensaje de prueba")

    assert "no pudimos procesar" in resultado.lower()

def test_clasificacion_vacia_cae_en_la_ruta_por_defecto():
    modelo_falso = MagicMock(return_value=AIMessage(content=""))
    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=construir_paso_clasificacion(modelo_falso),
        cadena_pregunta=RunnableLambda(lambda x: "ruta pregunta"),
    )

    assert cadena.invoke({"mensaje": ""}) == "ruta pregunta"

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-W", "ignore"]))