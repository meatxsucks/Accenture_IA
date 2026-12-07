# Corre los mismos 20 mensajes de medir_formato.py, ahora CON RAG (chat_tienda.py),
# y compara: especialidad correcta y productos citados (reales del catalogo vs inventados).
import glob
import json
import os
import re

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_openrouter import ChatOpenRouter

from chat_tienda import clasificar, responder
from indexar_tienda import CARPETA, COLECCION, PERSIST_DIR, leer_catalogo, titulo

TIENDA = os.path.dirname(__file__)
CODIGOS_REALES = {d.metadata["codigo"] for r in glob.glob(os.path.join(CARPETA, "*.md")) for d in leer_catalogo(r)}
PATRON_CODIGO = re.compile(r"\b[A-Z]{3}-\d{3}\b")

if __name__ == "__main__":
    with open(os.path.join(TIENDA, "mensajes_prueba.json"), encoding="utf-8") as f:
        casos = json.load(f)
    modelo = ChatOpenRouter(model="deepseek/deepseek-v4.1-flash")
    vectorstore = Chroma(
        collection_name=COLECCION,
        embedding_function=GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001"),
        persist_directory=PERSIST_DIR,
    )
    if vectorstore._collection.count() == 0:
        raise SystemExit("La coleccion 'tienda' esta vacia: corre primero indexar_tienda.py")

    titulo(f"PASO 1: {len(casos)} mensajes al chat con RAG (cada uno es una conversacion nueva)")
    resultados = []
    for caso in casos:
        especialidad = clasificar(modelo, [], caso["mensaje"], None)
        if especialidad is None:
            texto, encontrados = "", []
        else:
            texto, encontrados = responder(modelo, vectorstore, [], caso["mensaje"], especialidad)
        citados = sorted(set(PATRON_CODIGO.findall(texto)))
        inventados = [c for c in citados if c not in CODIGOS_REALES]
        ok = especialidad == caso["especialidad"]
        resultados.append({**caso, "especialidad_rag": especialidad, "encontrados": encontrados,
                           "citados": citados, "inventados": inventados, "respuesta": texto})
        marca = "OK   " if ok else "FALLA"
        print(f"{marca} {caso['mensaje']:<80} {especialidad or '-':<12} cita: {', '.join(citados) or '-'}")

    titulo("PASO 2: antes (sin RAG) vs ahora (con RAG)")
    n = len(resultados)
    fallas = sum(r["especialidad_rag"] != r["especialidad"] for r in resultados)
    con_producto = sum(bool(set(r["citados"]) & CODIGOS_REALES) for r in resultados)
    inventados = sum(len(r["inventados"]) for r in resultados)
    print(f"fallan la especialidad:        sin RAG  1 de {n}  |  con RAG {fallas} de {n}")
    print(f"cita un producto del catalogo: sin RAG  0 de {n}  |  con RAG {con_producto} de {n}")
    print(f"codigos inventados:            con RAG {inventados}")

    salida = os.path.join(TIENDA, "resultados_rag.json")
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    print(f"\nDetalle guardado en {salida}")
