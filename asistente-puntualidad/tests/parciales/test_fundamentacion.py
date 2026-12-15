from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No encuentro ese servicio o no tiene datos en esa franja."
CUMPLE = [
    {
        "fuente": "programa_operacion",
        "texto": "El servicio 506 (ida, punta_manana) cumplio el 80.0 % "
        "de las salidas programadas.",
    }
]


def codigos(respuesta, fragmentos):
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos(CUMPLE[0]["texto"], CUMPLE) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    respuesta = "El servicio 506 cumplio el 95.0 %."
    assert codigos(respuesta, CUMPLE) == ["cifra_inventada"]


def test_una_tabla_que_no_se_recupero_se_detecta():
    respuesta = "El servicio 506 cumplio el 80.0 % segun validaciones_bip."
    assert codigos(respuesta, CUMPLE) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_una_tabla_no_cuentan():
    respuesta = "El 506 cumplio el 80.0 % segun validaciones_bip_2024."
    assert codigos(respuesta, CUMPLE) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Si, cumplio todas sus salidas.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Si, el 95 %.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    respuesta = "El servicio 506 cumplio el 80.0 %, nueve de diez salidas."
    assert codigos(respuesta, CUMPLE) == []
