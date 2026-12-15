# Referencia de la API

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el servicio.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |

**Ejemplos**

#### E-01. El servicio esta listo

```
curl -s http://127.0.0.1:8000/salud
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

## POST /consultas

Preguntar por la puntualidad de un servicio.

Devuelve la respuesta y las tablas que la respaldan.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Pregunta del usuario, entre 3 y 500 caracteres. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada invalida. |

**Ejemplos**

#### E-02. Una pregunta que los datos responden

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál fue el cumplimiento del servicio 506 en la punta mañana?"}'
```

Respuesta: estado **200**.

```json
{
  "respuesta": "El servicio 506 (ida, punta_manana) cumplio el 80.0 % de las salidas programadas. Se observaron 8 de 10 salidas.",
  "fuentes": [
    "programa_operacion",
    "posiciones"
  ]
}
```

#### E-03. Una pregunta legitima sin datos

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál fue el cumplimiento del 506 en la noche?"}'
```

Respuesta: estado **200**.

```json
{
  "respuesta": "No encuentro ese servicio o no tiene datos en esa franja.",
  "fuentes": []
}
```

#### E-04. Falta el campo pregunta

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"question": "cumplimiento del 506"}'
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

## GET /servicios/{codigo}/cumplimiento

Cumplimiento de frecuencia de un servicio.

Porcentaje de salidas observadas sobre las programadas en la franja.

**Parametros**

| Nombre | Donde | Regla | Descripcion |
|--------|-------|-------|-------------|
| `codigo` | path | formato `^[A-Za-z0-9]{1,6}$` | Codigo del servicio: letras y numeros, hasta 6. |
| `sentido` | query | formato `^(ida\|regreso)$` | ida o regreso. |
| `franja` | query | formato `^(punta_manana\|punta_tarde)$` | punta_manana o punta_tarde. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | El recurso no existe. |
| 422 | Entrada invalida. |

**Ejemplos**

#### E-05. Un servicio con datos

```
curl -s http://127.0.0.1:8000/servicios/506/cumplimiento
```

Respuesta: estado **200**.

```json
{
  "servicio": "506",
  "sentido": "ida",
  "franja": "punta_manana",
  "porcentaje": 80.0,
  "fuentes": [
    "programa_operacion",
    "posiciones"
  ]
}
```

#### E-06. Un servicio sin datos

```
curl -s http://127.0.0.1:8000/servicios/210/cumplimiento
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No hay datos de cumplimiento del servicio 210 (ida, punta_manana)."
}
```

#### E-07. Un codigo mal formado

```
curl -s http://127.0.0.1:8000/servicios/506-A/cumplimiento
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "codigo",
      "problema": "String should match pattern '^[A-Za-z0-9]{1,6}$'"
    }
  ]
}
```

## Formato de los errores

Todos los errores tienen la misma forma:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Codigo estable del error. |
| `mensaje` | Explicacion legible del error. |
| `campos` | Detalle por campo, si aplica. |
