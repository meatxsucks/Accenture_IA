"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no esta al dia
Se ejecuta desde asistente-puntualidad.
"""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS
from servicio.cadena import SALIDAS
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        minimo, maximo = esquema["minLength"], esquema["maxLength"]
        partes.append(f"{minimo} a {maximo} caracteres")
    if "pattern" in esquema:
        # Un | sin escapar parte la celda de la tabla: (ida|regreso).
        patron = esquema["pattern"].replace("|", r"\|")
        partes.append(f"formato `{patron}`")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


def python_de(ej):
    """El mismo ejemplo como una linea de Python."""
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return (
        'python -c "import httpx2; '
        f'r = {llamada}; print(r.status_code, r.json())"'
    )


def datos_extra(ruta):
    """Tablas que el contrato no tiene y quien usa la API necesita."""
    if ruta == "/salud":
        lineas = ["**Campos de la respuesta**", ""]
        lineas.append("| Campo | Significado |")
        lineas.append("|-------|-------------|")
        for nombre, texto in SALUD_CAMPOS.items():
            lineas.append(f"| `{nombre}` | {texto} |")
        return lineas + [""]
    if ruta.startswith("/servicios/"):
        lineas = ["**Datos que existen (sinteticos)**", ""]
        lineas += [
            "| Servicio | Sentido | Franja | Programadas | Observadas |",
            "|----------|---------|--------|-------------|------------|",
        ]
        for (servicio, sentido, franja), n in SALIDAS.items():
            lineas.append(
                f"| `{servicio}` | {sentido} | {franja} | "
                f"{n['programadas']} | {n['observadas']} |"
            )
        return lineas + ["", "Cualquier otra combinacion da 404.", ""]
    return []


def ejecutar(cliente, ej):
    r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    return r.status_code, r.json()


def ruta_de(ejemplo_ruta):
    """/servicios/506/cumplimiento se documenta bajo su plantilla."""
    if ejemplo_ruta.startswith("/servicios/"):
        return "/servicios/{codigo}/cumplimiento"
    return ejemplo_ruta


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    return [
        f"#### {ej['id']}. {ej['titulo']}",
        "",
        "```",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]


def seccion_operacion(cliente, spec, metodo, ruta, op):
    titulo = f"## {metodo.upper()} {ruta}"
    lineas = [titulo, "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    # Esta ruta tiene un parametro de ruta y dos de consulta: una sola tabla.
    if op.get("parameters"):
        lineas += [
            "**Parametros**",
            "",
            "| Nombre | Donde | Regla | Descripcion |",
            "|--------|-------|-------|-------------|",
        ]
        for p in op["parameters"]:
            lineas.append(
                f"| `{p['name']}` | {p['in']} | {regla(p['schema'])} | "
                f"{p['description']} |"
            )
        lineas.append("")
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]
        campos = esquema_de(spec, ref["schema"]["$ref"])["properties"]
        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Regla | Descripcion |",
            "|-------|-------|-------------|",
        ]
        for nombre, e in campos.items():
            lineas.append(
                f"| `{nombre}` | {regla(e)} | {e['description']} |"
            )
        lineas.append("")
    lineas += ["**Respuestas**", "", "| Estado | Significado |"]
    lineas.append("|--------|-------------|")
    for codigo, r in op["responses"].items():
        texto = CORRECTA if codigo == "200" else r["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas.append("")
    lineas += datos_extra(ruta)
    lineas += ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        es_esta = ej["metodo"] == metodo.upper()
        if es_esta and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = [
        "## Formato de los errores",
        "",
        "Todos los errores tienen la misma forma:",
        "",
        "| Campo | Descripcion |",
        "|-------|-------------|",
    ]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e['description']} |")
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {
        (ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS
    }
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    # /salud depende del entorno: se genera como lo ve quien clona, sin clave.
    with patch.dict(os.environ):
        os.environ.pop("OPENROUTER_API_KEY", None)
        os.environ["ENTORNO"] = "desarrollo"
        cliente = TestClient(app, raise_server_exceptions=False)
        spec = app.openapi()
        lineas = [
            "# Referencia de la API",
            "",
            "Generado por `generar_api_md.py`: cada respuesta es la que "
            "el servicio devuelve. No se edita a mano.",
            "",
            f"Direccion base: {BASE}",
            "",
        ]
        for ruta, metodos in spec["paths"].items():
            for metodo, op in metodos.items():
                lineas += seccion_operacion(
                    cliente, spec, metodo, ruta, op
                )
        lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8")
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: "
                  "ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
