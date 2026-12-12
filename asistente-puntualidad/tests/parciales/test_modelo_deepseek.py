import pytest

from servicio import modelo_deepseek
from servicio.config import ConfiguracionIncompleta


class RespuestaFalsa:
    def __init__(self, contenido):
        self.contenido = contenido

    def raise_for_status(self):
        pass

    def json(self):
        return {"choices": [{"message": {"content": self.contenido}}]}


def test_envia_el_prompt_y_devuelve_un_texto(monkeypatch):
    enviados = []

    def post_falso(url, **kwargs):
        enviados.append(kwargs["json"])
        return RespuestaFalsa("El 506 cumplio el 80.0 %.")

    monkeypatch.setenv("OPENROUTER_API_KEY", "clave-falsa")
    monkeypatch.setattr(modelo_deepseek.requests, "post", post_falso)
    texto = modelo_deepseek.ModeloDeepSeek().generar("el prompt")
    assert texto == "El 506 cumplio el 80.0 %."
    assert enviados[0]["messages"][0]["content"] == "el prompt"


def test_contrato_si_no_llega_un_texto_avisa(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "clave-falsa")
    monkeypatch.setattr(
        modelo_deepseek.requests, "post", lambda url, **kw: RespuestaFalsa(None)
    )
    with pytest.raises(RuntimeError):
        modelo_deepseek.ModeloDeepSeek().generar("el prompt")


def test_sin_clave_no_llega_a_usar_la_red(monkeypatch):
    def red_prohibida(url, **kwargs):
        raise AssertionError("uso la red sin clave")

    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(modelo_deepseek.requests, "post", red_prohibida)
    with pytest.raises(ConfiguracionIncompleta):
        modelo_deepseek.ModeloDeepSeek().generar("el prompt")
