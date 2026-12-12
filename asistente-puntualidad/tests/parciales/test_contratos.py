import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir

PREGUNTA = "El 506 de ida cumple en punta manana?"


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt):
        return {"respuesta": "El 506 cumplio el 80.0 %."}


def test_un_fragmento_correcto_cumple_el_contrato():
    fragmentos = [{"fuente": "posiciones", "texto": "Hola."}]
    exigir(list[Fragmento], fragmentos, "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    fragmentos = [{"fuente": "posiciones", "contenido": "Hola."}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    fragmentos = [{"fuente": "posiciones", "contenido": "SECRETO"}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    assert "SECRETO" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(
    monkeypatch,
):
    monkeypatch.setattr(
        cadena, "recuperar", lambda pregunta: [{"contenido": "x"}]
    )
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA)
    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    modelo = ModeloQueDevuelveUnObjeto()
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA, modelo=modelo)
    assert "generar" in str(error.value)
