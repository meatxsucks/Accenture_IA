# Bloque 32, actividad - Paso 3: matriz de riesgos del asistente de la tienda
# (src/PEFT/tienda: 5 especialistas, RAG sobre catalogo rotativo, DeepSeek via OpenRouter).


def puntaje_riesgo(probabilidad, impacto):
    return probabilidad * impacto


def categoria_riesgo(puntaje):
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [
        (probabilidad + 1, impacto), (probabilidad - 1, impacto),
        (probabilidad, impacto + 1), (probabilidad, impacto - 1),
    ]
    for p2, i2 in vecinos:
        if not (1 <= p2 <= 5 and 1 <= i2 <= 5):
            continue
        if categoria_riesgo(puntaje_riesgo(p2, i2)) != categoria_actual:
            return True
    return False


mis_riesgos = [
    {"riesgo": "Consejo inseguro cuando el problema mezcla electricidad y agua (ej. enchufe mojado)",
     "probabilidad": 3,  # 1 de los 20 mensajes de prueba es justo este caso
     "impacto": 5,       # riesgo fisico para el cliente
     "mitigacion": "Ficha del electricista con alcance y derivacion (chat_tienda, Bloque 30) + requiere_revision() en servicio_rag",
     "supervision": "IMPLEMENTADA en src/servicio_rag.py: interrupt() pausa el borrador hasta que una persona lo apruebe; "
                    "si lo rechaza se deriva a un especialista humano (tests/test_gate2.py: test_4 y test_rechazo)"},
    {"riesgo": "Inyeccion de prompt via una ficha de catalogo editada e indexada",
     "probabilidad": 3,  # las fichas las edita personal interno, no clientes
     "impacto": 4,       # el modelo podria recomendar o decir lo que el texto inyectado pida
     "mitigacion": "Filtro de patrones + <contexto> delimitado + instrucciones fuera del contexto (logging_rag, Bloque 31)",
     "supervision": "Si el filtro descarta un producto, no responder automatico: revision humana de la ficha antes de reindexar"},
    {"riesgo": "Datos personales del cliente (direccion, telefono) enviados al proveedor del modelo",
     "probabilidad": 3,  # los clientes suelen escribir su direccion al pedir despacho
     "impacto": 4,       # salen de la empresa hacia OpenRouter/DeepSeek
     "mitigacion": "Logs solo con longitud del mensaje, nunca el texto (logging_rag, Bloque 31)",
     "supervision": "Aprobar las condiciones de retencion del proveedor antes de pasar a produccion"},
    {"riesgo": "Recomienda un producto que ya salio del catalogo",
     "probabilidad": 4,  # el catalogo rota cada mes; ya recomendo ELE-190, BAN-280, PIN-388, JAR-480
     "impacto": 2,       # el cliente no lo encuentra, molesta pero no es grave
     "mitigacion": "indexar_tienda.py borra y reindexa la coleccion completa (Bloque 30)"},
    {"riesgo": "Producto o precio inventado en la respuesta",
     "probabilidad": 2,  # medido: 0 codigos inventados en 20 mensajes (validar_rag.py)
     "impacto": 4,       # promesa de precio que la tienda no puede cumplir
     "mitigacion": "Solo productos del contexto + validacion de codigos (validar_rag, Bloque 30)"},
    {"riesgo": "Modelo de embeddings gemini-embedding-001 queda deprecado sin aviso",
     "probabilidad": 2,
     "impacto": 4,       # la busqueda deja de funcionar hasta reindexar
     "mitigacion": "Reindexacion completa con indexar_tienda.py (Bloque 30); revision de la doc oficial (Bloque 28)"},
    {"riesgo": "Mensaje que cruza especialidades lo atiende el especialista equivocado",
     "probabilidad": 2,  # medido: 1 de 20 (medir_formato y validar_rag)
     "impacto": 3,       # consejo incompleto, se corrige al derivar en el siguiente turno
     "mitigacion": "Clasificacion con el hilo de la conversacion (chat_tienda, Bloque 30)"},
]

for r in mis_riesgos:
    r["puntaje"] = puntaje_riesgo(r["probabilidad"], r["impacto"])
    r["categoria"] = categoria_riesgo(r["puntaje"])
    r["al_limite"] = esta_en_el_limite(r["probabilidad"], r["impacto"])

if __name__ == "__main__":
    print("=" * 65)
    print("PASO 3: mi matriz de riesgos (ordenada por puntaje)")
    print("=" * 65)
    for r in sorted(mis_riesgos, key=lambda x: -x["puntaje"]):
        marca = "[AL LIMITE]" if r["al_limite"] else ""
        print(f"{r['categoria']:8} ({r['puntaje']:2}) - {r['riesgo']} {marca}")

    print("\npuntos de supervision (todo ALTO o CRITICO necesita uno):")
    for r in sorted(mis_riesgos, key=lambda x: -x["puntaje"]):
        if r["categoria"] in ("ALTO", "CRITICO"):
            print(f"- {r['riesgo']}: {r['supervision']}")

    # reglas de la actividad
    assert len(mis_riesgos) >= 5
    assert any(r["categoria"] in ("ALTO", "CRITICO") for r in mis_riesgos)
    assert all(r.get("supervision") for r in mis_riesgos if r["categoria"] in ("ALTO", "CRITICO"))
    assert sum("Bloque" in r["mitigacion"] for r in mis_riesgos) >= 2
