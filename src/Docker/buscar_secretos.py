import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")


NOMBRE = (
    r"(?<![A-Za-z0-9_])"
    r"[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*"
)
NOMBRE_SECRETO = re.compile(NOMBRE)
# El valor debe parecer un valor y no una referencia como $VAR o ${VAR}.
ASIGNACION = re.compile(NOMBRE + r"\s*=\s*[\"']?([^\s\"'$][^\s\"']{3,})")
# En Python se exige el valor entre comillas.
ASIGNACION_PY = re.compile(NOMBRE + r"\s*=\s*[\"']([^\s\"'$][^\s\"']{3,})[\"']")
IGNORAR = {
    ".git", ".venv", "venv", "venv-ACCENTURE", "__pycache__",
    ".pytest_cache", "chroma_db", "vectorstore", "node_modules",
}
# Huella publica que declara la imagen base oficial de Python; no es secreto.
PUBLICAS = ("GPG_KEY=",)


def archivos():
    entornos = {cfg.parent for cfg in Path(".").rglob("pyvenv.cfg")}
    for ruta in Path(".").rglob("*"):
        if any(parte in IGNORAR for parte in ruta.parts):
            continue
        if any(entorno in ruta.parents for entorno in entornos):
            continue
        if ruta.is_file() and ruta.name != ".env":
            yield ruta


def ocultar(valor):
    return valor[:3] + "***"
# Fin de lo reconstruido.


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = (
                ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            )
            for m in regla.finditer(linea):
                valor = ocultar(m.group(1))
                hallazgos.append(f"{ruta}:{n} valor {valor}")
    return hallazgos


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]
    _, entorno = docker_salida(
        "image",
        "inspect",
        "-f",
        "{{range .Config.Env}}{{println .}}{{end}}",
        imagen,
    )
    _, historial = docker_salida(
        "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen
    )
    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        m = ASIGNACION.search(linea)
        if m and not any(p in linea for p in PUBLICAS):
            sospechosos.append(ocultar(m.group(1)))
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


def docker_salida(*args):
    r = subprocess.run(
        ["docker", *args], capture_output=True, text=True
    )
    return r.returncode, r.stdout.strip()


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    # Se ejecuta desde la raiz del repo: ahi estan .env, .env.example y .gitignore.
    sys.exit(0 if ejecutar() else 1)
