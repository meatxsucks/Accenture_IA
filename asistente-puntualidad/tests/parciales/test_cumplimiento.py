from servicio import cadena
from servicio.logica import cumplimiento


def test_506_ida_en_punta_manana():
    assert cumplimiento("506", "ida", "punta_manana") == (
        80.0,
        ["programa_operacion", "posiciones"],
    )


def test_redondea_a_un_decimal(monkeypatch):
    monkeypatch.setitem(
        cadena.SALIDAS,
        ("999", "ida", "punta_manana"),
        {"programadas": 3, "observadas": 2},
    )
    porcentaje, _ = cumplimiento("999", "ida", "punta_manana")
    assert porcentaje == 66.7


def test_servicio_inexistente_devuelve_none():
    assert cumplimiento("X99", "ida", "punta_manana") is None


def test_servicio_sin_datos_en_esa_franja_devuelve_none():
    assert cumplimiento("210", "ida", "punta_manana") is None


def test_no_corrige_sentidos_mal_escritos():
    assert cumplimiento("506", "IDA", "punta_manana") is None


def test_contrato_es_porcentaje_con_fuentes_o_none():
    for servicio in ("506", "X99"):
        resultado = cumplimiento(servicio, "ida", "punta_manana")
        if resultado is not None:
            porcentaje, fuentes = resultado
            assert isinstance(porcentaje, float)
            assert all(isinstance(f, str) for f in fuentes)
