# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-15 04:42:04 |
| Commit del código | 590126a (sin cambios) |
| Python | 3.14.10 (equipo local) |
| Imágenes | puntualidad-cadena/api:0.4 (healthy), puntualidad-cadena/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor puntualidad-cadena/interfaz |
| API | real | contenedor puntualidad-cadena/api |
| Recuperación | simulado | palabras clave en memoria (cadena.py) |
| Modelo | simulado | ModeloSimulado, sin red ni clave |
| Datos de salidas | simulado | SALIDAS en cadena.py |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 111 pasan, 0 fallan.
- Ajustes: 6 iteraciones, 5 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Las 14 respuestas llegaron por la interfaz y la API en el primer intento, y dos corridas seguidas dieron lo mismo. El asistente depende de palabras exactas: con 12 de 12 todo parecía bien, pero un escenario de control mostró que confundía "salidas" con "ida". La prueba de transferencia encontró que los documentos decían que solo existía el 506 mientras el servicio respondía por el 210 en la punta tarde.

## Qué no se probó

El modelo real: DeepSeek no está conectado y todas las respuestas salen de ModeloSimulado, así que el tiempo de respuesta con un modelo de verdad (RNF-01) no está medido. Los datos de salidas son sintéticos: tres combinaciones de servicio, sentido y franja, de un solo periodo. Una pregunta por "mañana" (el día siguiente) o por una fecha responde con los datos de la punta mañana. Tampoco se probó con más de un usuario a la vez ni desde Windows.


## Siguiente paso

Agregar un escenario con "¿Cómo va a andar el 506 mañana?" y lograr que no responda con datos pasados.
