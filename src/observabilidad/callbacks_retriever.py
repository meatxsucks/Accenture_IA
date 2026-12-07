import logging, sys, json
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document
from typing import List

logger = logging.getLogger("trazas_pipeline")
logger.setLevel(logging.INFO)
h = logging.StreamHandler(sys.stdout)
h.setFormatter(logging.Formatter("%(message)s"))
logger.handlers = [h]
logger.propagate = False


class HandlerDeTrazas(BaseCallbackHandler):
    def on_retriever_start(self, serialized, query, *, run_id,
                           parent_run_id=None, tags=None, metadata=None,
                           **kwargs):
        logger.info(json.dumps({"evento": "retriever_start", "query_len": len(query)}))

    def on_retriever_end(self, documents, *, run_id, parent_run_id=None, **kwargs):
        logger.info(json.dumps({"evento": "retriever_end", "n_documentos": len(documents)}))


class RetrieverFijo(BaseRetriever):
    documentos: List[Document] = []

    def _get_relevant_documents(self, query, *, run_manager=None):
        return self.documentos


docs = [Document(page_content="Politica de devoluciones: 30 dias.",
                 metadata={"fuente": "manual.pdf"})]
retriever = RetrieverFijo(documentos=docs)
handler = HandlerDeTrazas()
resultado = retriever.invoke(
    "cual es la politica de devoluciones", config={"callbacks": [handler]},
)
