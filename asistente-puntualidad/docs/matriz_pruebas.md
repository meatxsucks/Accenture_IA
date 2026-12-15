# Matriz de Pruebas

Fecha: 2026-12-14
Huella de la matriz: b567ac69c89b
Escenarios: 5 de 5 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | mayusculas y espacios sobrantes | `POST /consultas {"pregunta": "  ¿CUÁL FUE EL CUMPLIMIENTO...` | 200; contiene '80.0 %'; fuentes ['programa_operacion', 'posiciones'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | 501 caracteres, uno sobre el limite | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | codigo bien escrito que no existe | `GET /servicios/X99/cumplimiento` | 404; contiene 'no_encontrado' | RF-03, CA-05 | PASA |  |
| MP-05 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
