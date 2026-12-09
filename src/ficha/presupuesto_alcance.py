# Bloque 33: presupuesto de alcance del Gate 3 (asistente-puntualidad-transporte).
# Mismas reglas de la leccion, con los requerimientos de mi ficha.

# Tareas con tecnologia que nunca usaste cuestan mas de lo que parece
FACTOR_NOVEDAD = 1.5
# 3 h por dia habil del 2 al 18 de diciembre (13 dias)
HORAS_DISPONIBLES = 39
# Parte reservada para pruebas, documentacion y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30
# Parte reservada para imprevistos
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

# novedad: FastAPI, Docker y la interfaz web son nuevos para mi (modulo 3).
# sistema_real: los datos del DTPM son publicos y tengo credenciales, asi que no cuentan
# como sistema real no disponible; las notificaciones a operadores si.
funcionalidades = [
    {"id": "RF-01", "horas": 3, "capa": "api",
     "nombre": "Endpoint de consulta con respuesta y fuentes",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-02", "horas": 3, "capa": "rag",
     "nombre": "Recuperacion con citas desde el indice por palabras clave",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-03", "horas": 5, "capa": "otra",
     "nombre": "Cumplimiento de frecuencia por servicio, sentido y franja",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-04", "horas": 3, "capa": "otra",
     "nombre": "Colector de posiciones y alertas del DTPM",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-05", "horas": 2, "capa": "otra",
     "nombre": "Comando que reconstruye la base y el indice",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-03", "horas": 3, "capa": "contenedor",
     "nombre": "Contenedor y compose que levantan el servicio",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-06", "horas": 2, "capa": "otra",
     "nombre": "Alertas registradas de un servicio",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-07", "horas": 2, "capa": "otra",
     "nombre": "Comparacion del cumplimiento de dos servicios",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-08", "horas": 4, "capa": "otra",
     "nombre": "Interfaz web que consulta a la API",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
    {"id": "RF-09", "horas": 6, "capa": "otra",
     "nombre": "Notificaciones en tiempo real a los operadores",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-10", "horas": 3, "capa": "rag",
     "nombre": "Recuperacion con embeddings Gemini y Chroma",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(
            f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
