# Bloque 32, actividad - Paso 2: punto de supervision humana antes de activar
# una version nueva del prompt de chat_tienda.py.
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

HUELLA = "9cb7b78fc6d2"  # version activa segun registro_prompts.py (Paso 1)


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def proponer(estado: EstadoDespliegue):
    return {}


def supervisar(estado: EstadoDespliegue):
    decision = interrupt({
        "motivo": "aprobar nueva version de prompt en produccion",
        "huella_propuesta": estado["huella_nueva"],
    })
    return {"aprobado": decision}


def aplicar(estado: EstadoDespliegue):
    if estado["aprobado"]:
        print("version", estado["huella_nueva"], "activada")
    else:
        print("version", estado["huella_nueva"], "rechazada, se mantiene la anterior")
    return {}


grafo = StateGraph(EstadoDespliegue)
grafo.add_node("proponer", proponer)
grafo.add_node("supervisar", supervisar)
grafo.add_node("aplicar", aplicar)
grafo.add_edge(START, "proponer")
grafo.add_edge("proponer", "supervisar")
grafo.add_edge("supervisar", "aplicar")
grafo.add_edge("aplicar", END)

app_despliegue = grafo.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    print("=" * 65)
    print("PASO 2: punto de supervision antes de activar la version nueva")
    print("=" * 65)

    # camino de aprobacion
    config = {"configurable": {"thread_id": "tienda-despliegue-1"}}
    resultado = app_despliegue.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)
    assert "__interrupt__" in resultado, "el despliegue no se detuvo a pedir aprobacion"
    print("pendiente:", app_despliegue.get_state(config).interrupts[0].value)
    resultado = app_despliegue.invoke(Command(resume=True), config=config)
    assert resultado["aprobado"] is True

    # camino de rechazo, con otro thread_id
    config2 = {"configurable": {"thread_id": "tienda-despliegue-2"}}
    app_despliegue.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config2)
    resultado = app_despliegue.invoke(Command(resume=False), config=config2)
    assert resultado["aprobado"] is False
