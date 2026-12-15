"""Elige el modelo que usa la cadena.

shortcut: DeepSeek (modelo_deepseek.py) aun no esta conectado, asi que
siempre se usa el simulado; conectarlo es la leccion de respaldos.
"""

from servicio.cadena import ModeloSimulado


def elegir_modelo():
    return ModeloSimulado()
