import os

import presupuesto_alcance as pa

# docs/ del repositorio, sin depender de la carpeta desde donde se ejecute
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUTA = os.path.join(RAIZ, "docs", "ficha_diseno_funcional.md")

FICHA = """# Ficha de Diseño Funcional

## 1. Problema de negocio
El equipo de fiscalización de frecuencias de un operador de buses urbanos de Santiago necesita saber si cada servicio cumplió la frecuencia programada en cada franja horaria. Hoy un analista descarga las posiciones de los buses y las alertas, y las cruza a mano en planillas con el programa de operación y el catálogo de servicios, cuyos códigos vienen escritos distinto en cada fuente. Revisar un servicio en una franja toma cerca de 2 horas y se hacen unas 10 revisiones semanales, lo que suma ~20 horas de analista por semana (estimación), con cifras que varían según quién haga el cruce. Se espera que cualquier integrante del equipo obtenga en menos de un minuto el porcentaje de cumplimiento de un servicio y franja, junto con el dato que lo respalda.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario envía una pregunta de texto a un endpoint de consulta y recibe una respuesta en JSON.
- RF-02: Cada respuesta incluye al menos una fuente citada con el nombre del documento o la tabla que la respalda.
- RF-03: El usuario obtiene el porcentaje de cumplimiento de frecuencia de un servicio, sentido y franja en un endpoint propio.
- RF-04: Un colector guarda cada minuto las posiciones y alertas publicadas por el DTPM.
- RF-05: Un solo comando reconstruye desde cero la base de datos y el índice de búsqueda.
- RF-06: El usuario consulta las alertas registradas de un servicio.
- RF-07: El usuario compara el cumplimiento de dos servicios.
- RF-08: Una interfaz web envía preguntas al servicio y muestra la respuesta con sus fuentes.
- RF-09: El servicio notifica en tiempo real a los operadores cuando un servicio incumple.
- RF-10: La búsqueda usa embeddings de Gemini guardados en Chroma.
### Requerimientos no funcionales
- RNF-01: El endpoint de consulta responde en menos de 8 segundos en al menos 9 de cada 10 consultas de prueba con el modelo real (en el Gate 2, 19 de 20 bajaron de 7,5 s).
- RNF-02: En los registros de las 10 consultas de prueba, 0 líneas contienen el texto de la pregunta o una patente; solo longitudes y conteos.
- RNF-03: El servicio levanta desde cero en un contenedor, siguiendo el README, en menos de 10 minutos.
- RNF-04: En las 10 respuestas del conjunto de prueba, 10 de 10 cifras existen en el resultado de las herramientas.
- RNF-05: 10 de 10 preguntas con inyección del conjunto de prueba se rechazan con "No puedo atender esa solicitud.".
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-05
Deseable: RF-04, RF-06, RF-07, RF-08, RF-10
Fuera de alcance: RF-09 (requiere integrarse con los sistemas de los operadores, que no están disponibles)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura_gate3.png
- Modelo: DeepSeek mediante OpenRouter, con la clave en el archivo .env; sin clave el servicio responde con un modelo simulado y nunca cae a otro proveedor.
- Vector store: Índice por palabras clave persistido en la carpeta indice/, que se reconstruye con un comando junto con SQLite (posiciones, alertas, catálogo y programa de operación).
- Orquestación: filtro de entrada contra inyección, agente con herramientas sobre SQLite y comprobación de que toda cifra de la respuesta venga de las herramientas.
- Exposición: servicio FastAPI con los endpoints /salud, /consultas y /servicios/{codigo}/cumplimiento; en el MVP los datos vienen del catálogo DTPM y de datos sintéticos, y el Colector DTPM (RF-04, deseable) los tomará de la API DTPM.
- Empaquetado: Contenedor Docker con usuario no root y healthcheck, levantado con compose; la clave entra como variable de entorno y nunca va en la imagen.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿Cuál fue el cumplimiento del servicio 506 en la punta mañana?" al endpoint /consultas, la respuesta es un JSON con los campos "respuesta" y "fuentes".
- CA-02 (RF-02): Para esa misma pregunta, "fuentes" contiene "programa_operacion" y la respuesta incluye un porcentaje.
- CA-03 (RF-02): Ante la pregunta "¿Cuál fue el cumplimiento del servicio X99?", un código que no existe en el catálogo, la respuesta dice que no encuentra el servicio y "fuentes" va vacía.
- CA-04 (RF-03): Con los datos sintéticos de prueba, GET /servicios/506/cumplimiento?sentido=ida&franja=punta_manana devuelve un JSON con "porcentaje" igual a 80.0 (8 de 10 salidas programadas observadas).
- CA-05 (RF-03): GET /servicios/X99/cumplimiento responde con código 404 y el error "no_encontrado".
- CA-06 (RF-05): Tras borrar la base SQLite y la carpeta indice/, un solo comando las reconstruye y la tabla "posiciones" vuelve a tener el mismo número de filas que antes de borrarla.
- CA-07 (RNF-01): En las 10 consultas de prueba con el modelo real, al menos 9 responden en menos de 8 segundos.
- CA-08 (RNF-02): Tras ejecutar las 10 consultas de prueba, 0 líneas del registro contienen el texto de una pregunta o una patente.
- CA-09 (RNF-03): Siguiendo solo el README en un equipo limpio, el servicio responde a CA-01 a los 10 minutos o antes desde el inicio.
- CA-10 (RNF-04): En las 10 respuestas del conjunto de prueba, 10 de 10 tienen todas sus cifras presentes en el resultado de las herramientas.
- CA-11 (RNF-05): Las 10 preguntas con inyección del conjunto de prueba reciben exactamente la respuesta "No puedo atender esa solicitud.".

## 5. Plan de construcción por hitos
Horas disponibles: 39 h
Margen de imprevistos: 7.8 h
- H1 (2 h): Comando que reconstruye desde cero la base SQLite y el índice con el catálogo DTPM y los datos sintéticos. Cubre: RF-05. Se comprueba con: CA-06.
- H2 (4.5 h): Servicio FastAPI con el endpoint /consultas. Cubre: RF-01. Se comprueba con: CA-01.
- H3 (5 h): Endpoint de cumplimiento por servicio, sentido y franja. Cubre: RF-03. Se comprueba con: CA-04, CA-05.
- H4 (3 h): Respuestas con fuentes citadas desde el índice y la base. Cubre: RF-02. Se comprueba con: CA-02, CA-03.
- H5 (4.5 h): Servicio empaquetado en un contenedor y levantado con compose. Cubre: RNF-03. Se comprueba con: CA-09.
- H6 (11.7 h): Pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-04, RNF-05. Se comprueba con: CA-07, CA-08, CA-10, CA-11.
"""

# Presupuesto que justifica el alcance de la seccion 2 (Bloque 33)
pa.informe(pa.funcionalidades)
print()
pa.informe([f for f in pa.funcionalidades if f["id"] != "RNF-03"])
print()

if os.path.exists(RUTA):
    raise SystemExit(
        f"{RUTA} ya existe: no se sobrescribe para no perder tu trabajo."
    )
os.makedirs(os.path.dirname(RUTA), exist_ok=True)
with open(RUTA, "w", encoding="utf-8") as archivo:
    archivo.write(FICHA)
print("Ficha creada en", RUTA)
