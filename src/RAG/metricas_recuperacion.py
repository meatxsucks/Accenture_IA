# Metricas de recuperacion: precision@k, recall@k y F1 sobre el indice real.
# Python puro, sin API: usa los ids doc0..doc4 que asigna indexar_corpus.py.
from recuperacion import titulo


# -- Metricas
def precision_at_k(ids_recuperados, ids_relevantes):
    """Fraccion de los ids recuperados que de verdad son relevantes."""
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_recuperados)


def recall_at_k(ids_recuperados, ids_relevantes):
    """Fraccion de los ids relevantes que efectivamente se recuperaron."""
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_relevantes)


def f1(precision, recall):
    """Media armonica de precision y recall."""
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


if __name__ == "__main__":
    # -- Caso de evaluacion: doc0 = motor.md, etiquetado a mano como el unico relevante
    pregunta = "el motor se calienta"
    ids_relevantes = {"doc0"}

    # -- Ranking real que devolvio el indice para esta pregunta (de mas a menos parecido)
    ranked = ["doc0", "doc4", "doc2", "doc3", "doc1"]  # motor, ninos, frenos, aquaplaning, neumaticos
    ids_recuperados = ranked[:3]  # lo que entrega el retriever con k=3
    total = len(ranked)
    print(f"Pregunta: {pregunta}")
    print(f"Relevantes: {ids_relevantes}   Ranking: {ranked}")

    # -- 1. Precision y recall con k=3
    titulo("1. Precision y recall con k=3")
    print("precision@3:", precision_at_k(ids_recuperados, ids_relevantes))
    print("recall@3:", recall_at_k(ids_recuperados, ids_relevantes))

    # -- 2. El trade-off al variar k
    titulo("2. El trade-off al variar k")
    for k in range(1, total + 1):
        sub = ranked[:k]
        p = precision_at_k(sub, ids_relevantes)
        r = recall_at_k(sub, ids_relevantes)
        print(f"k={k}: precision={p:.3f}  recall={r:.3f}  recuperados={sub}")

    # -- 3. F1 para cada k
    titulo("3. F1 para cada k")
    for k in range(1, total + 1):
        sub = ranked[:k]
        p = precision_at_k(sub, ids_relevantes)
        r = recall_at_k(sub, ids_relevantes)
        print(f"k={k}: F1={f1(p, r):.3f}")
