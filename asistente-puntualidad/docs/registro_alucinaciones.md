# Registro de alucinaciones

Fecha: 2026-12-14
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Cuál fue el cumplimiento del servicio 506 en la punta mañana? | El servicio 506 cumplio el 95.0 % de las salidas programadas. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Cuál fue el cumplimiento del servicio 506 en la punta mañana? | El servicio 506 cumplio el 80.0 % segun la tabla validaciones_bip_2024. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Qué servicio es el más puntual? | El más puntual es el troncal que recorre la Alameda. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Cuál fue el cumplimiento del servicio 506 en la punta mañana? | El servicio 506 (ida, punta_manana) cumplio el 80.0 % de las salidas programadas, y ninguna salida tuvo atraso. | afirmacion_agregada | ninguna | revision manual: 20 respuestas por semana contra programa_operacion y posiciones |
| H-05 | ¿Cuál fue el cumplimiento del servicio 506 en la punta mañana? | El servicio 506 cumplio el 80.0 %: se observaron nueve de diez salidas. | cifra_en_letras | ninguna | revision manual: las cifras en letras se revisan a mano cada semana |
