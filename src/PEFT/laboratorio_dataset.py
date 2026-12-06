
import json
import time
from collections import Counter

from google.genai import types

# -- Bloque 1: definir el dataset de entrenamiento
ejemplos_raw = [
    # --- pedido ---
    ("Quiero cancelar el pedido que hice ayer.",
     {"categoria": "pedido", "accion_sugerida": "verificar estado y cancelar si no fue despachado"}),
    ("Donde esta mi paquete? Debia llegar el lunes.",
     {"categoria": "pedido", "accion_sugerida": "consultar tracking y compartir el estado actual"}),
    ("Me equivoque de talla, puedo cambiar el pedido antes de que salga?",
     {"categoria": "pedido", "accion_sugerida": "modificar el pedido si aun no esta despachado"}),
    ("Hice el pedido hace una semana y sigue en preparacion.",
     {"categoria": "pedido", "accion_sugerida": "escalar a bodega y avisar nueva fecha al cliente"}),
    # --- pago ---
    ("Me cobraron dos veces la misma compra.",
     {"categoria": "pago", "accion_sugerida": "verificar cobro duplicado y derivar a pagos"}),
    ("Mi tarjeta fue rechazada pero el banco dice que hay fondos.",
     {"categoria": "pago", "accion_sugerida": "revisar el rechazo y sugerir otro medio de pago"}),
    ("Que medios de pago aceptan?",
     {"categoria": "pago", "accion_sugerida": "informar medios de pago disponibles"}),
    ("No me llego el comprobante de pago.",
     {"categoria": "pago", "accion_sugerida": "reenviar comprobante al correo registrado"}),
    # --- reembolso ---
    ("El producto llego roto y quiero mi plata de vuelta.",
     {"categoria": "reembolso", "accion_sugerida": "iniciar reembolso segun politica de devoluciones"}),
    ("Cuanto demora el reembolso a mi tarjeta?",
     {"categoria": "reembolso", "accion_sugerida": "informar plazo de reembolso y estado de la solicitud"}),
    ("Devolvi el producto hace 10 dias y no he recibido el dinero.",
     {"categoria": "reembolso", "accion_sugerida": "verificar recepcion del producto y acelerar el reembolso"}),
    ("Cual es la politica de devoluciones?",
     {"categoria": "reembolso", "accion_sugerida": "compartir la politica de devoluciones vigente"}),
    # --- cuenta ---
    ("No puedo entrar a mi cuenta, olvide la contrasena.",
     {"categoria": "cuenta", "accion_sugerida": "enviar enlace de recuperacion de contrasena"}),
    ("Quiero cambiar el correo de mi cuenta.",
     {"categoria": "cuenta", "accion_sugerida": "guiar la edicion de datos de la cuenta"}),
    ("Quiero eliminar mi cuenta y mis datos.",
     {"categoria": "cuenta", "accion_sugerida": "iniciar solicitud de eliminacion de cuenta"}),
    ("No me llega el correo de confirmacion al registrarme.",
     {"categoria": "cuenta", "accion_sugerida": "reenviar confirmacion y revisar el correo registrado"}),
    # --- envio ---
    ("Puse mal la direccion, la puedo cambiar?",
     {"categoria": "envio", "accion_sugerida": "actualizar direccion si el pedido no ha salido"}),
    ("Cuanto cuesta el despacho a regiones?",
     {"categoria": "envio", "accion_sugerida": "informar costo y plazo de despacho segun comuna"}),
    ("El repartidor dejo mi pedido en otra casa.",
     {"categoria": "envio", "accion_sugerida": "ubicar el pedido con el transportista y reenviar si corresponde"}),
    ("Puedo retirar en tienda en vez de despacho a domicilio?",
     {"categoria": "envio", "accion_sugerida": "informar opciones de retiro en tienda"}),
    # --- contacto_humano ---
    ("Quiero hablar con una persona, no con un bot.",
     {"categoria": "contacto_humano", "accion_sugerida": "derivar a un agente humano"}),
    ("Este es el tercer reclamo y nadie me responde.",
     {"categoria": "contacto_humano", "accion_sugerida": "escalar a supervisor con prioridad alta"}),
    ("Quiero dejar un reclamo formal por la atencion.",
     {"categoria": "contacto_humano", "accion_sugerida": "registrar el reclamo y derivar a servicio al cliente"}),
    ("A que numero o correo puedo escribirles?",
     {"categoria": "contacto_humano", "accion_sugerida": "entregar canales de contacto oficiales"}),
]

examples = [
    types.TuningExample(text_input=texto, output=json.dumps(salida, ensure_ascii=False))
    for texto, salida in ejemplos_raw
]



def titulo(texto):
    print("\n" + "=" * 65)
    print(texto)
    print("=" * 65)


# -- Bloque 2: Validar el dataset.
def validar_dataset(
    examples: list[types.TuningExample],
    claves_esperadas: tuple[str, ...] = ("categoria", "accion_sugerida"),
) -> list[str]:
    problemas = []
    vistos = set()
    for i, ej in enumerate(examples):
        if not ej.text_input or not ej.text_input.strip():
            problemas.append(f"ejemplo {i}: text_input vacio")
        if not ej.output or not ej.output.strip():
            problemas.append(f"ejemplo {i}: output vacio")
            continue
        if ej.text_input in vistos:
            problemas.append(f"ejemplo {i}: text_input duplicado")
        vistos.add(ej.text_input)
        try:
            salida = json.loads(ej.output)
        except json.JSONDecodeError:
            problemas.append(f"ejemplo {i}: output no es JSON valido")
            continue
        for clave in claves_esperadas:
            if clave not in salida:
                problemas.append(f'ejemplo {i}: output no tiene la clave "{clave}"')
    return problemas


# -- Bloque 3: Balance entre categorias.
def chequear_balance(ejemplos_raw: list[tuple[str, dict]], clave: str = "categoria") -> Counter:
    categorias = Counter(salida[clave] for _, salida in ejemplos_raw)
    return categorias


# -- Bloque 4: Esperar a que termine un trabajo de tuning.
def esperar_a_que_termine(client, nombre_trabajo: str, intervalo_segundos: int = 30) -> types.TuningJob:
    """Consulta el estado del trabajo hasta que termine, en cualquier sentido."""
    estados_finales = {
        types.JobState.JOB_STATE_SUCCEEDED,
        types.JobState.JOB_STATE_FAILED,
        types.JobState.JOB_STATE_CANCELLED,
        types.JobState.JOB_STATE_PARTIALLY_SUCCEEDED,
    }
    while True:
        trabajo = client.tunings.get(name=nombre_trabajo)
        print(f"estado actual: {trabajo.state}")
        if trabajo.state in estados_finales:
            return trabajo
        time.sleep(intervalo_segundos)


# -- Bloque 6 Armar el trabajo de tuning
def armar_config():
    return types.CreateTuningJobConfig(
        tuning_mode=types.TuningMode.TUNING_MODE_PEFT_ADAPTER,
        adapter_size=types.AdapterSize.ADAPTER_SIZE_FOUR,
        epoch_count=5,
        tuned_model_display_name="clasificador-atencion-cliente",
    )


def enviar_trabajo_tuning():
    """No se llama en el laboratorio: enviar el trabajo puede generar costo."""
    from dotenv import load_dotenv
    from google import genai

    load_dotenv()
    client = genai.Client()

    dataset = types.TuningDataset(examples=examples)
    config = armar_config()

    try:
        trabajo = client.tunings.tune(
            base_model="models/gemini-2.0-flash",
            training_dataset=dataset,
            config=config,
        )
        print(trabajo)
    except Exception as error:
        print("No se pudo crear el trabajo de tuning:", error)


if __name__ == "__main__":
    titulo("PASO 1: construir y validar el dataset")
    print(len(examples), "ejemplos construidos")
    problemas = validar_dataset(examples)
    print(f"{len(examples)} ejemplos, {len(problemas)} problemas encontrados")
    for p in problemas:
        print(" -", p)

    titulo("PASO 2: balance entre categorias")
    balance = chequear_balance(ejemplos_raw)
    for categoria, cuenta in balance.most_common():
        print(f"{categoria}: {cuenta}")
    print(f"razon max/min: {max(balance.values()) / min(balance.values()):.1f}x")

    # Bloque 5: Probar el validador con un dataset roto a proposito
    titulo("PASO 3: probar el validador con un dataset roto a proposito")
    examples_rotos = examples + [
        types.TuningExample(text_input="", output='{"categoria": "pedido"}'),
        types.TuningExample(text_input=ejemplos_raw[0][0], output="no es json"),
    ]
    problemas2 = validar_dataset(examples_rotos)
    print(f"{len(examples_rotos)} ejemplos, {len(problemas2)} problemas encontrados")
    for p in problemas2:
        print(" -", p)

    titulo("PASO 4: estados de un trabajo de tuning + config PEFT (sin enviar)")
    for estado in types.JobState:
        print(" ", estado)
    config = armar_config()
    print("tuning_mode:", config.tuning_mode)
    print("adapter_size:", config.adapter_size)
    print("epoch_count:", config.epoch_count)
    print("(configuración armada; no se envió ningún trabajo)")
