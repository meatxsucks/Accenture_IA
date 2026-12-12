import sys

import requests

from servicio import cadena, config

URL = "https://openrouter.ai/api/v1/chat/completions"
MODELO = "deepseek/deepseek-v4.1-flash"


class ModeloDeepSeek:
    """Modelo real: llama a DeepSeek por OpenRouter. Usa red y clave."""

    def generar(self, prompt):
        respuesta = requests.post(
            URL,
            headers={"Authorization": f"Bearer {config.clave_modelo()}"},
            json={
                "model": MODELO,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0,
            },
            timeout=30,
        )
        respuesta.raise_for_status()
        texto = respuesta.json()["choices"][0]["message"]["content"]
        if not isinstance(texto, str):
            raise RuntimeError("DeepSeek no devolvio un texto.")
        return texto


if __name__ == "__main__":
    print(cadena.ejecutar(sys.argv[1], modelo=ModeloDeepSeek()))
