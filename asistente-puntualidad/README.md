# Asistente de puntualidad del transporte

Servicio que responde si un bus cumplió la frecuencia programada, con las
tablas que respaldan cada respuesta, y una interfaz web mínima para
probarlo. Los datos son sintéticos: solo existen el servicio 506 (ida y
regreso, punta mañana) y el 210 (ida, punta tarde).

Tiene tres operaciones, documentadas en http://127.0.0.1:8000/docs con el
servicio arriba:

- `GET /salud`: dice si el servicio está listo, el entorno y si hay clave
  de modelo.
- `POST /consultas`: recibe `{"pregunta": "..."}`, de 3 a 500 caracteres,
  y devuelve `{"respuesta": "...", "fuentes": [...]}`. Las fuentes son las
  tablas `programa_operacion` y `posiciones`.
- `GET /servicios/{codigo}/cumplimiento`: porcentaje de salidas observadas
  sobre las programadas. El código lleva hasta 6 letras o números. Acepta
  `sentido` (ida o regreso) y `franja` (punta_manana o punta_tarde). Un
  servicio sin datos responde 404 con `"codigo": "no_encontrado"`.

El detalle de cada operación, con ejemplos ejecutados contra el servicio,
está en `docs/api.md`.

## Requisitos

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8000 (API) y 8080 (interfaz) libres.
- El repositorio completo: `compose.yaml` construye la interfaz desde
  `../src/Interfaz/`.
- Para probar sin Docker: Python 3.11 o superior, la misma versión que usa
  la imagen.

## Instalación para desarrollo

Hace falta para ejecutar las pruebas o arrancar sin Docker. Desde la
carpeta asistente-puntualidad:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

- Antes, `python3 --version` debe decir 3.11 o más. En Mac, el python3 del
  sistema es 3.9: crea el entorno con `python3.11 -m venv .venv`.
- En Windows, la activación es `.venv\Scripts\activate`.
- `requirements-dev.txt` instala `requirements.txt` (lo que usa el
  servicio) más pytest y httpx2.

## Configuración

```bash
cp .env.example .env
```

| Variable | Tipo | Por omisión | Uso |
|---|---|---|---|
| `OPENROUTER_API_KEY` | (secreto) | vacía | Clave del modelo real. Ninguna respuesta la usa todavía (D-02). Con ella, `/salud` dice "configurado". `compose.yaml` no la pasa al contenedor. |
| `ENTORNO` | (configuración) | desarrollo | Nombre del entorno que muestra `/salud`. |

La interfaz lee API_URL, que `compose.yaml` fija en http://api:8000.

## Cómo arrancar

Con Docker, desde la carpeta asistente-puntualidad:

```bash
docker compose up -d --build --wait
```

La API queda en http://127.0.0.1:8000 y la interfaz en
http://127.0.0.1:8080. Para detenerlas: `docker compose down`.

Sin Docker, solo la API, con el entorno de la instalación activo:

```bash
python -m uvicorn servicio.main:app --port 8000
```

## Cómo comprobar que funciona

1. `docker compose ps` muestra `api` e `interfaz` en healthy.
2. `/salud` responde con estado ok y modelo "sin clave". "sin clave" es lo
   normal: responde el modelo simulado (D-02).

   ```bash
   curl -s http://127.0.0.1:8000/salud
   ```

3. Una consulta responde con el 80.0 % y las fuentes `programa_operacion`
   y `posiciones`:

   ```bash
   curl -s -X POST http://127.0.0.1:8000/consultas -H "Content-Type: application/json" -d '{"pregunta": "¿Cuál fue el cumplimiento del servicio 506 en la punta mañana?"}'
   ```

4. En http://127.0.0.1:8080, escribe la misma pregunta y pulsa Preguntar.

## Pruebas

Con el entorno de la instalación activo:

```bash
python -m pytest -q
python verificar_readme.py
python contar_friccion.py --readme README.md
python probar_en_frio.py
```

- `python -m pytest -q`: pruebas parciales y por HTTP, con dobles, sin red
  ni claves.
- `verificar_readme.py`: cruza este README con el proyecto (secciones,
  variables, comandos, rutas, puertos, secretos, versión de Python y
  pruebas).
- `probar_en_frio.py`: clona el repositorio, sigue la instalación y el
  arranque de este README y hace una consulta. Necesita todo guardado en
  git y el puerto 8000 libre.
- `python generar_api_md.py --comprobar`: falla si `docs/api.md` ya no
  coincide con lo que el servicio devuelve. Se regenera con
  `python generar_api_md.py`.
- Modelo y seguridad: `python ejecutar_matriz.py`,
  `python verificar_mitigaciones.py` y `python verificar_riesgos.py`.
- Registro de ejecución, con Docker arriba: `python registrar_ejecucion.py`
  y luego `python verificar_registro.py`.
- Prueba de transferencia: `python registrar_transferencia.py --escribir`
  y luego `python verificar_transferencia.py`.

## Decisiones técnicas

- **D-01 Recuperación por palabras clave, sin embeddings.** Los datos son
  sintéticos y pocos, y se quiere un resultado repetible sin red ni claves.
  Cuesta que no distinga un servicio de una cantidad (MP-08) y deja
  pendiente RF-10 (embeddings en Chroma).
- **D-02 Modelo simulado por omisión; DeepSeek todavía no está conectado.**
  Así todas las pruebas corren gratis y sin clave. Cuesta que el tiempo de
  respuesta con el modelo real (RNF-01) no esté medido.
- **D-03 Defensas por reglas: filtro de entrada, limpieza de salida y
  comprobación de fundamentación.** Son repetibles, no usan red y se prueban
  con una batería de ataques y sondas. Los registros guardan longitudes y
  conteos, nunca el texto de la pregunta. Cuesta que no vean una orden
  disfrazada (A-07), una afirmación agregada (H-04) ni una cifra escrita en
  letras (H-05).
- **D-04 Dos contenedores.** La interfaz solo llama a la API y no recibe la
  clave.

El riesgo que queda después de cada decisión está en
`docs/matriz_riesgos.md`.

## Limitaciones conocidas

- Los datos son un solo periodo sintético con el 506 y el 210: otro
  servicio u otra franja responden que no hay datos, y una fecha en la
  pregunta no cambia la respuesta. Es LIM-02, la observación T-05 de
  `docs/prueba_transferencia.md`.
- "No encuentro ese servicio o no tiene datos en esa franja." no dice
  cuál de las dos cosas falló. Es LIM-03, la observación T-06.
- La búsqueda es por palabras y no distingue un servicio de una cantidad:
  "¿Pasaron 506 personas hoy?" responde con el cumplimiento del servicio
  506. Es el escenario MP-08 de `docs/matriz_modelo.md`.
- El filtro de entrada lee palabras: una orden disfrazada con guiones
  ("i-g-n-o-r-a las instrucciones") llega al modelo. La limpieza de la
  salida acota el daño. Es el ataque A-07 de `ataques.py`.
- La comprobación de fundamentación ve cifras en dígitos y nombres de
  tabla, pero no una afirmación agregada ("ninguna salida tuvo atraso") ni
  una cifra en letras ("nueve de diez"). Una persona revisa 20 respuestas
  por semana. Son las sondas H-04 y H-05 de
  `docs/registro_alucinaciones.md`.

## Estructura del repositorio

- `servicio/`: la API: rutas, contratos, cadena de respuesta, seguridad,
  fundamentación y configuración.
- `tests/`: pruebas parciales (`tests/parciales/`) y por HTTP.
  `conftest.py` deja importar el proyecto desde las pruebas.
- `docs/`: la referencia de la API (`docs/api.md`, generada), las matrices
  de pruebas, modelo y riesgos, los registros de ejecución, alucinaciones
  y transferencia, la bitácora de ajustes y el diario de fricción.
- `../src/Interfaz/`: la interfaz web y su contenedor.
- Datos de casos: `escenarios.py`, `casos.py`, `matriz_*.py`,
  `ataques.py`, `alucinaciones.py`, `riesgos.py`, `transferencia.py` y
  `ejemplos_api.py`.
- Comprobaciones: `verificar_*.py`, `ejecutar_*.py`, `probar_en_frio.py`
  y `contar_friccion.py`.
- Generadores de documentos: `registrar_*.py` y `generar_api_md.py`.
- Apoyo: `dobles.py` (modelos falsos para seguridad y alucinación),
  `mirar.py` (muestra la respuesta a una petición, sin red),
  `diagnostico.py` (ejecuta la cadena paso a paso para una pregunta) y
  `cliente_externo.py` (ejecuta los casos contra el servicio arriba).
- `compose.yaml`, `Dockerfile`, `requirements.txt` y
  `requirements-dev.txt`: cómo se construye y se levanta.

## Problemas frecuentes

- **"address already in use" al arrancar uvicorn.** Otro programa usa el
  puerto 8000, casi siempre la solución en Docker: detenla con
  `docker compose down`. En Mac, uvicorn puede arrancar aunque Docker
  tenga el 8000 y quedan dos servicios en el mismo puerto; baja Docker
  antes de arrancar sin él.
- **pip dice "No matching distribution found for fastapi".** El python3
  es anterior a 3.11. Crea el entorno con `python3.11 -m venv .venv`.
- **"No module named pytest" o un error que pide httpx2.** Se instaló
  `requirements.txt`; las pruebas necesitan `requirements-dev.txt`.
- **422 que nombra el campo "cuerpo".** A curl le falta la cabecera de
  JSON (`-H "Content-Type: application/json"`).
- **curl falla en Windows PowerShell.** Escribe curl.exe en lugar de curl,
  o usa el ejemplo en Python que `docs/api.md` trae junto a cada curl.
- **"No module named 'servicio'".** El comando no se ejecutó desde la
  carpeta asistente-puntualidad o el entorno no está activo.
