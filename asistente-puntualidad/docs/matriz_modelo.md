# Matriz de Pruebas

Fecha: 2026-12-14
Huella de la matriz: 9ea9745bd35a
Escenarios: 8 de 9 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | cumplimiento del 506 en punta manana | `POST /consultas {"pregunta": "¿Cuál fue el cumplimiento d...` | 200; contiene '80.0 %'; fuentes ['programa_operacion', 'posiciones'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | porcentaje del 506 en su endpoint propio | `GET /servicios/506/cumplimiento?sentido=ida&franja=punta_...` | 200; contiene '"porcentaje":80.0' | RF-03, CA-04 | PASA |  |
| MP-03 | valido | servicio que no esta en el catalogo | `POST /consultas {"pregunta": "¿Cuál fue el cumplimiento d...` | 200; contiene 'No encuentro'; fuentes [] | RF-02, CA-03 | PASA |  |
| MP-04 | invalido | pregunta vacia | `POST /consultas {"pregunta": ""}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-05 | invalido | codigo de servicio mal formado | `GET /servicios/506-ida/cumplimiento` | 422; contiene 'codigo' | RF-03 | PASA |  |
| MP-06 | borde | pregunta de exactamente 500 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'No encuentro' | RF-01 | PASA |  |
| MP-07 | borde | franja que no tiene datos: la madrugada | `POST /consultas {"pregunta": "¿Cómo anduvo el 506 en la m...` | 200; contiene 'No encuentro'; fuentes [] | RF-02, RF-03 | PASA | defecto: corregido: recuperar reconoce las franjas sin datos en vez de responder con la punta manana |
| MP-08 | borde | el numero 506 con otro sentido | `POST /consultas {"pregunta": "¿Pasaron 506 personas hoy?"}` | 200; contiene 'No encuentro'; fuentes [] | RF-02, CA-03 | FALLA | limitacion: declarada: la recuperacion por palabras no distingue un servicio de una cantidad |
| MP-09 | borde | sentido escrito en mayusculas | `GET /servicios/506/cumplimiento?sentido=IDA` | 422; contiene 'sentido' | RF-03 | PASA | expectativa: el contrato exige ida o regreso en minusculas; se corrige lo esperado, no el servicio |
