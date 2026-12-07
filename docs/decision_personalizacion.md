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

## 5. Validacion con RAG
Implementado en `src/PEFT/tienda/`: `indexar_tienda.py` (25 productos, 1 chunk por producto con
metadata `especialidad`), `chat_tienda.py` (clasifica, busca filtrando por especialidad y responde
con el prompt del especialista) y `validar_rag.py` (los mismos 20 mensajes de medir_formato.py).

| Metrica | Sin RAG | Con RAG |
|---|---|---|
| Fallan la especialidad | 1 de 20 | 1 de 20 |
| Citan un producto real del catalogo | 0 de 20 | 20 de 20 |
| Codigos de producto inventados | - | 0 |
| Citan al menos un producto nuevo (nov-dic 2026) | 0 de 20 | 16 de 20 |

- La unica falla es la misma en ambos casos: "tabique nuevo que quiero dejar pintado" se va a
  pinturas y estaba etiquetado como construccion. Es un mensaje que cruza dos especialidades.
- Los 10 productos nuevos del catalogo aparecen en alguna respuesta, aunque el modelo no los
  conoce: llegan solo por la busqueda.
- Limite: la busqueda filtra por una sola especialidad. En "filtracion en el baño y la pared con
  humedad" responde el gasfiter (BAN-312) pero no ofrece la pintura antihumedad (PIN-417); eso
  depende de que derive a pinturas en el siguiente turno, usando la memoria del hilo.
- Algunas respuestas recomiendan productos que salen del catalogo el 2026-12-31 (ELE-190, BAN-280,
  PIN-388, JAR-480). Son validos en diciembre; desde enero basta reindexar sin ellos.

Conclusion: el RAG cumple el objetivo (catalogo al dia y sin inventar productos) con el mismo nivel
de clasificacion, asi que se confirma la decision de la seccion 3.
