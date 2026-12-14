# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-14 22:25:59 |
| Commit del código | 12d7d21 (sin cambios) |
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
- Pruebas automáticas: 61 pasan, 0 fallan.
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

El asistente depende de palabras exactas. Con 12 de 12 todo parecía bien, pero un escenario de control mostró que confundía "salidas" con "ida".

## Qué no se probó

El modelo real: todas las respuestas salen de ModeloSimulado. Los datos de salidas también son simulados. "En la madrugada" y "mañana" (el día siguiente) todavía responden con datos de la punta mañana.

## Siguiente paso

Agregar un escenario con "¿Cómo va a andar el 506 mañana?" y lograr que no responda con datos pasados.
