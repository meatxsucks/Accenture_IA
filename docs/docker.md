# Servicio de cumplimiento en Docker

Cómo construir, levantar, verificar y detener el contenedor del servicio FastAPI de cumplimiento de frecuencia (`src/FastApi/servicio`). Todos los comandos se ejecutan desde la raíz del repositorio.

## Requisitos

- Docker en ejecución: `docker ps` responde sin error.
- Para los scripts de verificación: el entorno virtual activo (`source venv-ACCENTURE/bin/activate`), que ya trae `httpx2`. Las dependencias de prueba están en `src/Docker/requirements-dev.txt`.
- El puerto 8000 libre. Si `uvicorn` corre en local, se detiene con Ctrl+C.

## Archivos

| Archivo | Rol |
|---|---|
| `src/Docker/Dockerfile` | Imagen `python:3.11-slim`, usuario `app` (uid 10001), `HEALTHCHECK` sobre `/salud`, Uvicorn en `0.0.0.0:8000` |
| `.dockerignore` | Excluye `.env`, `.git`, entornos virtuales, `tests`, `docs` y carpetas de datos |
| `src/Docker/requirements.txt` | Dependencias de ejecución: fastapi, uvicorn, pydantic |
| `src/Docker/requirements-dev.txt` | `-r requirements.txt` más httpx2 y pytest |
| `src/Docker/verificar_dockerfile.py` | Revisa 7 reglas del Dockerfile sin construirlo |
| `src/FastApi/verificar_imagen.py` | Arranca la imagen en el puerto 8099 y hace 6 comprobaciones |
| `src/Docker/buscar_secretos.py` | Busca secretos en archivos, git, `.env.example` y la imagen |
| `compose.yaml` | Levanta la API (puerto 8000) y la interfaz (puerto 8080) |
| `src/Interfaz/` | Interfaz web mínima que consulta la API: `main.py`, `Dockerfile`, `requirements.txt` |
| `src/FastApi/verificar_stack.py` | Levanta la composición, hace 7 comprobaciones y la apaga |

El contexto de construcción de la API es la raíz del repositorio. Por eso el Dockerfile se indica con `-f` y el `.dockerignore` está en la raíz. La interfaz se construye solo con lo que hay en `src/Interfaz/`.

## Composición: API e interfaz

Forma recomendada de levantar la solución completa.

```bash
docker compose --env-file .env.example config --quiet
env -u OPENROUTER_API_KEY -u GEMINI_API_KEY docker compose --env-file .env.example up -d --build
docker compose ps
```

| Servicio | Dirección en el equipo | Dirección dentro de la red de Compose |
|---|---|---|
| `api` | http://127.0.0.1:8000 (documentación en `/docs`) | http://api:8000 |
| `interfaz` | http://127.0.0.1:8080 | — |

- `--env-file .env.example` entrega las claves vacías, y `env -u` quita las que estén exportadas en la terminal, porque Compose les da prioridad sobre el archivo. Así ningún contenedor de prueba recibe una clave real. Con un `.env` propio, se omiten ambas opciones.
- La interfaz arranca cuando la API está `healthy` (`depends_on` con `condition: service_healthy`).
- La interfaz llama a la API por el nombre del servicio, `http://api:8000`. Dentro de un contenedor, `localhost` es el propio contenedor.
- No ejecutar `docker compose config` sin `--quiet` con claves reales: imprime los valores resueltos.

```bash
curl -s http://127.0.0.1:8080/salud
curl -s "http://127.0.0.1:8080/preguntar?texto=El%20506%20de%20ida%20cumple%20en%20punta%20manana%3F"
docker compose logs --tail 3 interfaz api
docker compose down
```

Verificación automática (usa `.env.example` y quita las claves exportadas por sí sola):

```bash
python src/FastApi/verificar_stack.py
```

Resultado obtenido:

```
PASA  STK-1 compose.yaml valido -> compose.yaml es valido
PASA  STK-2 los servicios arrancan -> docker compose up --wait termino sin errores
PASA  STK-3 todos los servicios sanos -> servicios: {'api': 'healthy', 'interfaz': 'healthy'}
PASA  STK-4 la API responde -> GET http://127.0.0.1:8000/salud -> {'estado': 'ok', 'entorno': 'desarrollo', 'modelo': 'sin clave'}
PASA  STK-5 la interfaz llega a la API -> estado 200: {"respuesta":"El servicio 506 (ida, punta_manana) cumplio el
PASA  STK-6 la tabla de casos pasa -> 15 de 15 casos en la API
PASA  STK-7 se apaga sin dejar restos -> no queda ningun contenedor del proyecto

7 de 7 comprobaciones cumplidas
```

Las secciones siguientes levantan solo la API con `docker run`.

## Construir

```bash
python src/Docker/verificar_dockerfile.py
docker build --progress=plain -f src/Docker/Dockerfile -t asistente-puntualidad/api:0.3 .
docker images asistente-puntualidad/api
```

`verificar_dockerfile.py` debe terminar en `7 de 7 reglas cumplidas`. En el build, la línea `transferring context` debe mostrar pocos bytes; si muestra megabytes, el `.dockerignore` no se está aplicando.

## Levantar

```bash
docker run -d --name puntualidad -p 8000:8000 asistente-puntualidad/api:0.3
docker ps
```

A los pocos segundos, `STATUS` pasa de `(health: starting)` a `(healthy)`. Para usar otro puerto del equipo: `-p 8001:8000`.

## Variables de entorno

La imagen se construye sin secretos; las variables se entregan al crear el contenedor. Sin ninguna, el servicio arranca igual.

| Variable | Tipo | Por omisión |
|---|---|---|
| `OPENROUTER_API_KEY` | Secreto | sin valor: `/salud` informa `"modelo": "sin clave"` |
| `ENTORNO` | Configuración | `desarrollo` |

```bash
docker run -d --name puntualidad -p 8000:8000 --env-file <archivo.env> asistente-puntualidad/api:0.3
curl -s http://127.0.0.1:8000/salud
```

- Para pruebas se usa un archivo con claves falsas, fuera del repositorio. El `.env` con las claves reales no se pasa a contenedores de prueba.
- Las variables se fijan al crear el contenedor: si cambia el archivo, hay que eliminarlo y crear otro.
- `.env.example` documenta los nombres, sin valores. `.env` está en `.gitignore` y en `.dockerignore`.
- `python src/Docker/buscar_secretos.py asistente-puntualidad/api:0.3` revisa archivos, git, `.env.example` y la imagen; debe dar `5 de 5`.

## Verificar

```bash
curl -i http://127.0.0.1:8000/salud
docker exec puntualidad id
docker exec puntualidad ls -a /app
python src/FastApi/cliente_externo.py
```

| Comprobación | Resultado esperado |
|---|---|
| `/salud` | `200 OK` con `{"estado":"ok"}` |
| `id` | `uid=10001(app) gid=10001(app)` |
| `ls -a /app` | solo `requirements.txt` y `servicio` |
| `cliente_externo.py` | `15 de 15 casos cumplidos` |

Documentación interactiva: http://127.0.0.1:8000/docs

Verificación automática, que crea y borra su propio contenedor `verificacion-imagen` en el puerto 8099:

```bash
python src/FastApi/verificar_imagen.py asistente-puntualidad/api:0.3
```

Resultado obtenido:

```
PASA  IMG-1 la imagen existe -> imagen asistente-puntualidad/api:0.3
PASA  IMG-2 el contenedor responde en /salud -> GET /salud en el puerto 8099
PASA  IMG-3 no corre como administrador -> uid del proceso: 10001
PASA  IMG-4 sin claves ni git dentro -> contenido de /app: ['.', '..', 'requirements.txt', 'servicio']
PASA  IMG-5 la tabla de casos pasa -> 15 de 15 casos
PASA  IMG-6 el contenedor se declara sano -> estado de salud: healthy

6 de 6 comprobaciones cumplidas
```

## Registros

```bash
docker logs puntualidad
docker logs -f puntualidad          # en vivo, salir con Ctrl+C
docker inspect --format "{{.State.Health.Status}}" puntualidad
```

## Detener

```bash
docker stop puntualidad
docker rm puntualidad
```

Tras cambiar código o el Dockerfile hay que volver a construir y verificar: la imagen no se actualiza sola.

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `ModuleNotFoundError: No module named 'servicio'` en `docker logs` | Se construyó desde `src/Docker` y la imagen no lleva el código | Construir desde la raíz con `-f src/Docker/Dockerfile .` |
| `curl: (56) Connection reset by peer` con el contenedor `Up` | Uvicorn escucha en `127.0.0.1` | El `CMD` debe llevar `--host 0.0.0.0` |
| `Conflict. The container name "/puntualidad" is already in use` | Ya existe un contenedor con ese nombre | `docker rm -f puntualidad` |
| `port is already allocated` | Otro contenedor o el Uvicorn local usa el puerto | Detenerlo, o publicar en otro puerto con `-p 8001:8000` |
| `pull access denied for asistente-puntualidad/api` | La etiqueta no se construyó en este equipo | `docker images asistente-puntualidad/api` y construir la etiqueta que falta |
| `No module named 'httpx2'` al correr un script | Entorno virtual inactivo | `source venv-ACCENTURE/bin/activate` |
