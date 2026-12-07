import logging, sys, json
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models.fake import FakeListLLM

# mismo logger que callbacks_retriever.py, repetido para que el archivo sea autocontenido
logger = logging.getLogger("trazas_pipeline")
logger.setLevel(logging.INFO)
h = logging.StreamHandler(sys.stdout)
h.setFormatter(logging.Formatter("%(message)s"))
logger.handlers = [h]
logger.propagate = False


class HandlerDeTrazasLLM(BaseCallbackHandler):
    def on_llm_start(self, serialized, prompts, *, run_id, parent_run_id=None,
                     tags=None, metadata=None, **kwargs):
        logger.info(json.dumps({"evento": "llm_start", "n_prompts": len(prompts)}))

    def on_llm_end(self, response, *, run_id, parent_run_id=None, tags=None,
                   **kwargs):
        texto = response.generations[0][0].text
        logger.info(json.dumps({"evento": "llm_end", "chars_respuesta": len(texto)}))


llm = FakeListLLM(responses=["Esta es una respuesta simulada, sin llamar a ninguna API real."])
resultado = llm.invoke(
    "cual es la politica de devoluciones",
    config={"callbacks": [HandlerDeTrazasLLM()]},
)
