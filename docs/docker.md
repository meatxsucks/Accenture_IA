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

El contexto de construcción es la raíz del repositorio. Por eso el Dockerfile se indica con `-f` y el `.dockerignore` está en la raíz.

## Construir

```bash
python src/Docker/verificar_dockerfile.py
docker build --progress=plain -f src/Docker/Dockerfile -t asistente-soporte:0.3 .
docker images asistente-soporte
```

`verificar_dockerfile.py` debe terminar en `7 de 7 reglas cumplidas`. En el build, la línea `transferring context` debe mostrar pocos bytes; si muestra megabytes, el `.dockerignore` no se está aplicando.

## Levantar

```bash
docker run -d --name soporte -p 8000:8000 asistente-soporte:0.3
docker ps
```

A los pocos segundos, `STATUS` pasa de `(health: starting)` a `(healthy)`. Para usar otro puerto del equipo: `-p 8001:8000`.

## Variables de entorno

La imagen se construye sin secretos; las variables se entregan al crear el contenedor. Sin ninguna, el servicio arranca igual.

| Variable | Tipo | Por omisión |
|---|---|---|
| `GEMINI_API_KEY` | Secreto | sin valor: `/salud` informa `"modelo": "sin clave"` |
| `ENTORNO` | Configuración | `desarrollo` |

```bash
docker run -d --name soporte -p 8000:8000 --env-file <archivo.env> asistente-soporte:0.3
curl -s http://127.0.0.1:8000/salud
```

- Para pruebas se usa un archivo con claves falsas, fuera del repositorio. El `.env` con las claves reales no se pasa a contenedores de prueba.
- Las variables se fijan al crear el contenedor: si cambia el archivo, hay que eliminarlo y crear otro.
- `.env.example` documenta los nombres, sin valores. `.env` está en `.gitignore` y en `.dockerignore`.
- `python src/Docker/buscar_secretos.py asistente-soporte:0.3` revisa archivos, git, `.env.example` y la imagen; debe dar `5 de 5`.

## Verificar

```bash
curl -i http://127.0.0.1:8000/salud
docker exec soporte id
docker exec soporte ls -a /app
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
python src/FastApi/verificar_imagen.py asistente-soporte:0.3
```

Resultado obtenido:

```
PASA  IMG-1 la imagen existe -> imagen asistente-soporte:0.3
PASA  IMG-2 el contenedor responde en /salud -> GET /salud en el puerto 8099
PASA  IMG-3 no corre como administrador -> uid del proceso: 10001
PASA  IMG-4 sin claves ni git dentro -> contenido de /app: ['.', '..', 'requirements.txt', 'servicio']
PASA  IMG-5 la tabla de casos pasa -> 15 de 15 casos
PASA  IMG-6 el contenedor se declara sano -> estado de salud: healthy

6 de 6 comprobaciones cumplidas
```

## Registros

```bash
docker logs soporte
docker logs -f soporte          # en vivo, salir con Ctrl+C
docker inspect --format "{{.State.Health.Status}}" soporte
```

## Detener

```bash
docker stop soporte
docker rm soporte
```

Tras cambiar código o el Dockerfile hay que volver a construir y verificar: la imagen no se actualiza sola.

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `ModuleNotFoundError: No module named 'servicio'` en `docker logs` | Se construyó desde `src/Docker` y la imagen no lleva el código | Construir desde la raíz con `-f src/Docker/Dockerfile .` |
| `curl: (56) Connection reset by peer` con el contenedor `Up` | Uvicorn escucha en `127.0.0.1` | El `CMD` debe llevar `--host 0.0.0.0` |
| `Conflict. The container name "/soporte" is already in use` | Ya existe un contenedor con ese nombre | `docker rm -f soporte` |
| `port is already allocated` | Otro contenedor o el Uvicorn local usa el puerto | Detenerlo, o publicar en otro puerto con `-p 8001:8000` |
| `pull access denied for asistente-soporte` | La etiqueta no se construyó en este equipo | `docker images asistente-soporte` y construir la etiqueta que falta |
| `No module named 'httpx2'` al correr un script | Entorno virtual inactivo | `source venv-ACCENTURE/bin/activate` |
