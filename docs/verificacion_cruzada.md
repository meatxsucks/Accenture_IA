# Verificación cruzada del despliegue
Revisor: Matías Cruz (autorrevisión)
Repositorio revisado: Accenture_IA (rama main)
Fecha: 2026-12-11
Se siguió únicamente: README.md

Autorrevisión hecha el mismo día de la entrega, sobre un clon limpio del commit 2ed2f86 descargado de GitHub, sin claves en el entorno de la terminal y sin imágenes previas del proyecto.

## Resultado por criterio
- VC-1 (clon limpio): PASA - `git clone` desde GitHub en una carpeta nueva; `docker compose version` dio v2.40.3; `lsof -i :8000` y `lsof -i :8080` no imprimieron nada.
- VC-2 (configuración documentada): PASA - `cp .env.example .env` dejó las 3 variables que explica el README (`OPENROUTER_API_KEY`, `GEMINI_API_KEY`, `ENTORNO`), con las claves vacías.
- VC-3 (arranque con un comando): PASA - `docker compose up -d --build` construyó las dos imágenes desde cero; `api` quedó Healthy y luego arrancó `interfaz`.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró `api` e `interfaz` en healthy a los 8 segundos; http://127.0.0.1:8000/docs respondió 200 y http://127.0.0.1:8080 mostró "Asistente de puntualidad del transporte".
- VC-5 (comportamiento verificable): PASA - `curl -s http://127.0.0.1:8000/salud` dio `{"estado":"ok","entorno":"desarrollo","modelo":"sin clave"}`; la pregunta del 506 dio 80.0 % con fuentes `programa_operacion` y `posiciones`; `python src/FastApi/verificar_stack.py` terminó en 7 de 7.
- VC-6 (sin secretos y apagado limpio): FALLA - `python src/Docker/buscar_secretos.py asistente-puntualidad/api:0.3` dio 4 de 5 (SEC-1 falló); `docker compose down` sí dejó 0 contenedores del proyecto en `docker ps -a`.

## Hallazgos
- Hallazgo 1 (VC-6): SEC-1 marcó 16 valores dentro de `.venv-rev/lib/python3.12/site-packages/fastapi/`, el entorno virtual que creó el revisor; el README decía "un entorno virtual activo" sin nombre ni comando, y `buscar_secretos.py` solo saltaba los nombres `.venv`, `venv` y `venv-ACCENTURE`.
  Decisión: aceptado - el README ahora da el comando `python3 -m venv .venv` y `buscar_secretos.py` salta cualquier carpeta con `pyvenv.cfg`; repetido en el mismo clon con `.venv-rev`, dio 5 de 5.
