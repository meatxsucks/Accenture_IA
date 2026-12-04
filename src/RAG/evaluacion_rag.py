# Evaluacion de la recuperacion: precision y recall promedio sobre un conjunto de casos.
# Python puro: no necesita API. Ids de indexar_corpus.py:
# doc0 motor, doc1 neumaticos, doc2 frenos, doc3 aquaplaning, doc4 ninos


def titulo(texto):
    print("\n" + "=" * 65)
    print(texto)
    print("=" * 65)


# -- Conjunto de evaluacion: etiquetado leyendo el corpus, no el retriever
casos_evaluacion = [
    {"pregunta": "el motor se calienta", "ids_relevantes": {"doc0"}},
    {"pregunta": "fallan los frenos", "ids_relevantes": {"doc2"}},
    {"pregunta": "patina por la lluvia", "ids_relevantes": {"doc3"}},
    {"pregunta": "se quema un fusible", "ids_relevantes": set()},  # el corpus no lo responde
]


# -- Metricas, con validaciones para listas vacias
def precision_at_k(ids_recuperados: list[str], ids_relevantes: set[str]) -> float:
    """Fraccion de los ids recuperados que son relevantes.
    Devuelve 0.0 si el retriever no devolvio ningun id."""
    if not ids_recuperados:
        return 0.0
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_recuperados)


def recall_at_k(ids_recuperados: list[str], ids_relevantes: set[str]) -> float | None:
    """Fraccion de los ids relevantes que se recuperaron.
    Devuelve None si el caso no tiene ids relevantes (no hay nada que recuperar)."""
    if not ids_relevantes:
        return None
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_relevantes)


def promediar(valores) -> float:
    """Promedio que ignora los None y evita dividir por cero."""
    validos = [v for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else 0.0


def evaluar(casos, obtener_ids, k=3):
    """Corre cada caso, calcula precision y recall, y los promedia."""
    resultados = []
    for caso in casos:
        ids_recuperados = obtener_ids(caso["pregunta"])[:k]
        p = precision_at_k(ids_recuperados, caso["ids_relevantes"])
        r = recall_at_k(ids_recuperados, caso["ids_relevantes"])
        resultados.append({"pregunta": caso["pregunta"][:40], "precision": round(p, 3), "recall": r})
    precision_promedio = promediar(x["precision"] for x in resultados)
    recall_promedio = promediar(x["recall"] for x in resultados)
    return resultados, round(precision_promedio, 3), round(recall_promedio, 3)


def evaluar_recuperacion(retriever, casos, k=3):
    """Version real: pide los chunks al retriever de Chroma (usa la API de embeddings)."""
    return evaluar(casos, lambda pregunta: [c.id for c in retriever.invoke(pregunta)], k)


# -- Resultados fijos: lo que devolvio tu indice real en ejecuciones anteriores (k=3)
ids_recuperados_por_pregunta = {
    "el motor se calienta": ["doc0", "doc4", "doc2"],
    "fallan los frenos": ["doc2", "doc1", "doc3"],
    "patina por la lluvia": ["doc3", "doc2", "doc1"],
    "se quema un fusible": ["doc1", "doc0", "doc2"],
}


if __name__ == "__main__":
    titulo(f"PASO 1: el conjunto de evaluacion ({len(casos_evaluacion)} preguntas etiquetadas)")
    for caso in casos_evaluacion:
        print(f" {caso['pregunta']!r} -> relevantes: {caso['ids_relevantes'] or '{}'}")

    titulo("PASO 2: precision_at_k y recall_at_k")
    print("precision_at_k y recall_at_k definidas.")
    print("evaluar_recuperacion definida (esta es la version que usa un retriever real).")

    titulo("PASO 3: corriendo la agregacion sobre resultados ya fijos (simulados)")
    resultados, p_prom, r_prom = evaluar(casos_evaluacion, ids_recuperados_por_pregunta.__getitem__)
    for r in resultados:
        print(r)
    print("precision promedio:", p_prom)
    print("recall promedio:", r_prom)
