import criterios_demo as cd


def consultar_roto(pregunta):
    return {"respuesta": "El servicio 506 cumplio el 80.0 % de las salidas."}


cd.consultar = consultar_roto
cd.ejecutar(cd.CRITERIOS)
