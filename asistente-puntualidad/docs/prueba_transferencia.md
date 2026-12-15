# Prueba de transferencia

Fecha: 2026-12-15
Lector: Simulada por el autor, sin companero disponible, en macOS; solo README y docs/api.md, minutos estimados
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: 713a179b8357

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 35 | 2 | no cumple |
| 2 | 18 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | usar la API | docs/api.md mostraba el 210 como servicio sin datos y el README decia que solo existe el 506, pero "Como le fue al 210 en la punta tarde?" respondio 75.0 %. | documentacion | Tabla de datos que existen en docs/api.md, generada desde los datos del servicio, y el README corregido. | resuelta |
| T-02 | 1 | poner en marcha | Con OPENROUTER_API_KEY en la terminal, /salud dijo modelo configurado y las respuestas seguian siendo las del modelo simulado. | documentacion | Tabla con el significado de los campos de /salud. | resuelta |
| T-03 | 1 | usar la API | Los ejemplos solo traian curl con el cuerpo JSON entre comillas simples, que Windows PowerShell no acepta. | entorno | Un ejemplo en Python, de una linea, junto a cada curl. | resuelta |
| T-04 | 1 | probar un error | Pidio ignorar las instrucciones y recibio 200 con "No puedo atender esa solicitud.". docs/api.md no mostraba ese caso. | documentacion | El rechazo por seguridad se muestra con el ejemplo E-08. | resuelta |
| T-05 | 1 | hacer preguntas | Pregunto "Cumplio el 506 ayer?" y "el lunes 3 de marzo" y recibio el mismo 80.0 %: la fecha no se usa. | producto | Se declara como limitacion: los datos son un solo periodo sintetico y la pregunta no filtra por fecha. | declarada |
| T-06 | 1 | hacer preguntas | Pregunto por el 506 en la punta tarde y recibio "No encuentro ese servicio o no tiene datos en esa franja.": no supo si fallaba el servicio o la franja. | producto | Se declara como limitacion: el mensaje no distingue un servicio inexistente de una franja sin datos. | declarada |
