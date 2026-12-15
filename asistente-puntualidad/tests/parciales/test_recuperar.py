from servicio.cadena import recuperar


def test_506_ida_trae_el_cumplimiento_y_las_salidas():
    fragmentos = recuperar("El 506 de ida cumple en punta mañana?")
    assert [f["texto"] for f in fragmentos] == [
        "El servicio 506 (ida, punta_manana) cumplio el 80.0 % "
        "de las salidas programadas.",
        "Se observaron 8 de 10 salidas.",
    ]


def test_210_tarde_trae_los_datos_de_la_tarde():
    fragmentos = recuperar("Como anduvo el 210 en punta tarde?")
    assert fragmentos[0]["texto"] == (
        "El servicio 210 (ida, punta_tarde) cumplio el 75.0 % "
        "de las salidas programadas."
    )


def test_servicio_fuera_del_catalogo_no_trae_nada():
    assert recuperar("Cual fue el cumplimiento del servicio X99?") == []


def test_servicio_sin_datos_en_esa_franja_no_trae_nada():
    assert recuperar("Como anduvo el 210 en punta manana?") == []


def test_no_distingue_mayusculas():
    assert recuperar("506 REGRESO") == recuperar("506 regreso")


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    for pregunta in ("506 ida", "506 regreso", "210 tarde"):
        fragmentos = recuperar(pregunta)
        assert fragmentos
        for fragmento in fragmentos:
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(v, str) for v in fragmento.values())


def test_vuelta_es_lo_mismo_que_regreso():
    assert recuperar("506 vuelta") == recuperar("506 regreso")


def test_ida_y_regreso_trae_los_dos_sentidos():
    assert recuperar("506 ida y regreso") == (
        recuperar("506 ida") + recuperar("506 regreso")
    )

def test_la_noche_no_tiene_datos():
    assert recuperar("Como anduvo el 506 en la noche?") == []

def test_salidas_no_se_confunde_con_ida():
    assert recuperar("salidas 506 regreso") == recuperar("506 regreso")

def test_otra_franja_no_responde_con_la_manana():
    for franja in ("la madrugada", "el mediod\u00eda", "el mediodi\u0301a"):
        assert recuperar(f"Como anduvo el 506 en {franja}?") == []