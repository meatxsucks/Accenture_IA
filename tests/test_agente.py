import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "agente"))

import herramientas
from agente import ejecutor_agente, registrar_traza


def test_agente_usa_herramienta_de_envio():
    resultado = ejecutor_agente.invoke({
        "entrada": "¿Dónde está mi pedido AR12345?",
        "chat_history": [],
    })

    herramienta_usada = resultado["intermediate_steps"][0][0].tool

    assert herramienta_usada == "consultar_estado_envio_con_historial"
    print(resultado["output"])


def test_agente_no_usa_herramienta_para_pregunta_general():
    resultado = ejecutor_agente.invoke({
        "entrada": "¿Cómo puedo contactar a soporte?",
        "chat_history": [],
    })

    assert resultado["intermediate_steps"] == []


ENVIO_PRUEBA = {"actual": "en tránsito", "historial": ["en tránsito"]}


@pytest.fixture(autouse=True)
def datos_limpios(monkeypatch):
    """Cada test parte con un envío sin reagendar y sin aprobaciones."""
    monkeypatch.setitem(herramientas.ESTADOS, "AR12345", dict(ENVIO_PRUEBA))
    monkeypatch.setattr(herramientas, "registro_aprobaciones", [])


def reembolsar(monkeypatch, aprueba):
    monkeypatch.setattr(herramientas, "esperar_aprobacion", lambda mensaje: aprueba)
    return herramientas.generar_reembolso.invoke(
        {"numero_pedido": "AR12345", "monto": 150}
    )


def reagendar(numero, fecha):
    return herramientas.reagendar_envio.invoke(
        {"numero_seguimiento": numero, "nueva_fecha": fecha}
    )


def test_reembolso_rechazado(monkeypatch):
    assert "no aprobado" in reembolsar(monkeypatch, False)
    assert herramientas.registro_aprobaciones[0]["aprobado"] is False


def test_reembolso_aprobado(monkeypatch):
    assert "generado" in reembolsar(monkeypatch, True)
    assert herramientas.registro_aprobaciones[0]["aprobado"] is True


def test_reagendar_valido_informa_la_fecha_anterior():
    reagendar("AR12345", "2026-12-10")

    resultado = reagendar("AR12345", "2026-12-12")

    assert "antes: 2026-12-10" in resultado
    assert herramientas.ESTADOS["AR12345"]["fecha_entrega"] == "2026-12-12"


@pytest.mark.parametrize("numero, fecha", [("AR12345", "mañana"), ("XX000", "2026-12-10")])
def test_reagendar_invalido_no_cambia_nada(numero, fecha):
    reagendar(numero, fecha)

    assert herramientas.ESTADOS["AR12345"] == ENVIO_PRUEBA
    assert "XX000" not in herramientas.ESTADOS


def test_registrar_traza_escribe_una_linea(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    registrar_traza("cliente_1", "¿Dónde está?", {"output": "En tránsito."})

    lineas = (tmp_path / "trazas_agente.jsonl").read_text(encoding="utf-8").splitlines()
    registro = json.loads(lineas[0])
    assert len(lineas) == 1
    assert registro["session_id"] == "cliente_1"
    assert registro["entrada"] == "¿Dónde está?"
    assert registro["acciones"] == []
    assert registro["respuesta_final"] == "En tránsito."


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v", "-s", "-W", "ignore"]))
