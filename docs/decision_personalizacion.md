# Decision de personalizacion

## 1. El problema
Un asistente conversacional de una tienda de mejoramiento del hogar actua como 5 especialistas (construccion, electricidad, bano, pinturas, jardin). Debe responder con el catalogo vigente, que rota cada mes, mantener separado el conocimiento de cada especialidad y seguir el hilo de la conversacion cuando un problema toca otra especialidad.

## 2. Resultado del metodo de decision
- RAG: 5 puntos
- PEFT: 3 puntos
- Fine-tuning completo: 0 puntos

**Recomendacion: RAG**

## 3. Tecnica elegida y por que
Elijo RAG. El catalogo rota cada mes (productos que entran y salen el 2026-12-31), y eso
solo se mantiene al dia reindexando, no reentrenando. El formato no es el problema: en una
prueba real con DeepSeek fallo 1 de 20 mensajes (umbral 3), y la unica falla fue un mensaje
que cruza dos especialidades. Las 5 variantes se resuelven con un prompt de sistema por
especialista y filtrando la busqueda por especialidad, sin entrenar un adapter por cada una.
PEFT queda como segunda opcion solo si las fallas de formato suben a 3 de 20 o mas.

## 4. Que necesitaras para ejecutarla
- Indexar las 5 fichas de especialista con metadata `especialidad` y reindexar cuando cambie el catalogo.
- Un prompt de sistema por especialista (rol, tono, alcance y que deriva).
- Memoria de conversacion para mantener el hilo y derivar cuando el problema toca otra especialidad.
- Repetir medir_formato.py con los 20 mensajes de prueba despues de cada cambio.
