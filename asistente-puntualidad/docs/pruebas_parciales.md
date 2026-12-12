# Plan de pruebas parciales

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) | lista de {fuente, texto} | ninguno: datos simulados | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contexto | sí |
| generar (modelo simulado) | texto del prompt | texto de la respuesta | prompts escritos a mano | tests/parciales/test_modelo.py | devuelve un diccionario en lugar de un texto | sí |
| generar (DeepSeek) | texto del prompt | texto de la respuesta | requests.post falso y clave falsa | tests/parciales/test_modelo_deepseek.py | acepta una respuesta que no es texto | sí |
| empaquetar | texto y fragmentos | pareja (texto, fuentes sin repetir) | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno, clave, estado del modelo | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| cumplimiento | servicio, sentido y franja | pareja (porcentaje, fuentes) o None | ninguno: datos simulados | tests/parciales/test_cumplimiento.py | un servicio sin datos devuelve 0 % en lugar de None | sí |

## Cómo repetir cada defecto

Desde `asistente-puntualidad/`, con el entorno virtual activo. El script trabaja sobre una copia temporal; el código no se modifica.

```bash
# recuperar
python verificar_defectos.py servicio/cadena.py '"texto": f"El servicio' '"contenido": f"El servicio' tests/parciales/test_recuperar.py
# construir_prompt
python verificar_defectos.py servicio/cadena.py '{contexto}' '' tests/parciales/test_prompt.py
# generar (modelo simulado)
python verificar_defectos.py servicio/cadena.py 'return lineas[0] if lineas' 'return {"respuesta": lineas[0]} if lineas' tests/parciales/test_modelo.py
# generar (DeepSeek)
python verificar_defectos.py servicio/modelo_deepseek.py 'if not isinstance(texto, str):' 'if False:' tests/parciales/test_modelo_deepseek.py
# empaquetar
python verificar_defectos.py servicio/cadena.py 'if fragmento["fuente"] not in fuentes:' 'if True:' tests/parciales/test_empaquetar.py
# configuración
python verificar_defectos.py servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_config.py
# cumplimiento
python verificar_defectos.py servicio/cadena.py 'return None' 'return 0.0, FUENTES' tests/parciales/test_cumplimiento.py
```
