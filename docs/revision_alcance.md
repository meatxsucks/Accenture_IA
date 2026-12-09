# Registro de Revisión Cruzada de Alcance

> **Proyecto evaluado:** asistente-puntualidad-transporte (Gate 3)  
> **Autor del proyecto:** Matías Cruz  
> **Revisor:** Matías Cruz (autorrevisión)  
> **Fecha de revisión:** 2026-12-09  
> **Unidad:** U3.1 - Diseño funcional del proyecto (Bloque 34)  
> **Base de la revisión:** pauta de cinco criterios y salida de `python3 src/ficha/resumen_ficha.py`

---

## 1. Pauta de Evaluación Rápida (Lista de Cotejo)

| Criterio Evaluado | Cumple (Sí/No) | Observación del Revisor |
| :--- | :---: | :--- |
| 1. El problema describe un dolor operativo real sin nombrar la solución. | **Sí** | ~20 horas de analista por semana (estimación) cruzando planillas a mano; resultado esperado: menos de un minuto por consulta. |
| 2. Cada RF es observable, cada RNF lleva un número y el MVP tiene cinco imprescindibles o menos. | **Sí** | 10 RF y 5 RNF con cifras; 4 imprescindibles; RF-09 fuera de alcance porque requiere sistemas de los operadores. |
| 3. Las decisiones de arquitectura se apoyan en componentes ya construidos y el diagrama coincide con el texto. | **No** | Modelo, filtro de inyección y logging vienen del Gate 2, pero el diagrama muestra el Colector DTPM, que quedó como deseable (Hallazgo 1). |
| 4. Cada imprescindible y cada RNF tiene un criterio concreto, y hay al menos un caso negativo. | **Sí** | 11 criterios, ninguno faltante; casos negativos en CA-03, CA-05 y CA-11. |
| 5. Los hitos terminan en algo ejecutable y la suma de horas respeta el tope. | **Sí** | 6 hitos, 30.7 h de 31.2 h posibles (39 h menos 7.8 h de margen); ningún criterio ni hito suelto. |

---

## 2. Acierto Principal Destacado por el Revisor

> **Acierto:**  
> Los criterios de los RNF reutilizan las cifras de la sección 2 (8 segundos, 0 líneas con la pregunta, 10 minutos, 10 de 10), así que se comprueban sin reinterpretar nada.

---

## 3. Hallazgos Constructivos y Resoluciones del Autor

### Hallazgo 1: El Colector DTPM aparece como fuente de datos del MVP

- Hallazgo 1 (criterio 3): El diagrama y la sección 3 muestran el Colector DTPM alimentando los datos, pero RF-04 quedó como deseable.
  Decisión: aceptado. Cambio: la sección 3 ahora dice que en el MVP los datos vienen del catálogo DTPM y de datos sintéticos, y que el colector es deseable.

* **Qué vi:** la sección 3 decía "el Colector DTPM alimenta los datos desde la API DTPM", y el presupuesto de 39 h dejó RF-04 fuera del MVP.
* **Por qué importa:** quien lea la ficha espera un colector funcionando en el MVP.
* **Qué propongo:** aclarar en la sección 3 de dónde salen los datos del MVP.

---

### Hallazgo 2: RNF-04 y RNF-05 sin horas de construcción

- Hallazgo 2 (criterio 2): RNF-04 y RNF-05 (cifras verificadas y filtro de inyección) no tienen horas propias y solo se comprueban en H6.
  Decisión: rechazado. Motivo: el filtro de inyección se reutiliza del Gate 2 y la comprobación de cifras se construye dentro de H4, junto con las fuentes.

* **Qué vi:** ningún hito de construcción los nombra en "Cubre:".
* **Por qué importa:** lo que no tiene horas suele quedar sin construir.
* **Qué propongo:** asignarles horas en un hito propio.

---

### Hallazgo 3: CA-04 depende de datos que todavía no existen

- Hallazgo 3 (criterio 4): CA-04 exige un 80.0 % que depende de datos sintéticos que todavía no existen.
  Decisión: aplazado. Se vuelve a evaluar en H1, al generar los datos sintéticos con 8 de 10 salidas observadas.

* **Qué vi:** el valor esperado está fijado antes de crear los datos de prueba.
* **Por qué importa:** si los datos no producen ese valor, el criterio falla por los datos y no por el servicio.
* **Qué propongo:** fijar el valor cuando existan los datos sintéticos.
