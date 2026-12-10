# Registro de pruebas de la API
Fecha: 2026-12-09
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 15 de 15 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01/CA-02: consulta con fuente y porcentaje | POST /consultas {"pregunta": "Cual fue el cumplimiento d... | 200 | 200 | PASA |
| V-02 | CA-03: servicio que no esta en el catalogo | POST /consultas {"pregunta": "Cual fue el cumplimiento d... | 200 | 200 | PASA |
| V-03 | CA-04: cumplimiento del 506 ida en punta manana | GET /servicios/506/cumplimiento?sentido=ida&franja=punta_manana | 200 | 200 | PASA |
| V-04 | comprobacion de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacia | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | codigo de servicio mal formado | GET /servicios/506-ida/cumplimiento | 422 | 422 | PASA |
| I-08 | sentido que no existe | GET /servicios/506/cumplimiento?sentido=norte | 422 | 422 | PASA |
| I-09 | CA-05: servicio sin datos de cumplimiento | GET /servicios/X99/cumplimiento | 404 | 404 | PASA |
| I-10 | metodo no permitido | GET /consultas | 405 | 405 | PASA |
| I-11 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
