# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-04: "vuelta" no se reconoce y responde con la ida | configuración (palabras clave) | reconocer "vuelta" como regreso | 8 de 12 | 9 de 12 | conservar |
| 2 | E-02: la respuesta no incluye las salidas observadas | prompt (instrucción) | pedir "todo el contexto" en INSTRUCCION | 9 de 12 | 10 de 12 | conservar |
| 3 | E-07: al preguntar por ida y regreso responde un solo sentido | configuración (palabras clave) | buscar todos los sentidos que nombra la pregunta | 10 de 12 | 11 de 12 | conservar |
| 4 | E-09: "en la noche" responde con los datos de la mañana | configuración (palabras clave) | no devolver datos si la pregunta dice "noche" | 11 de 12 | 12 de 12 | conservar |
| 5 | "¿Cómo va a andar el 506 mañana?" responde con datos pasados | configuración (palabras clave) | exigir "punta" para aceptar "mañana" como franja | 12 de 12 | 11 de 12 | descartar |
| 6 | E-14 (control): "salidas" se confunde con "ida" | configuración (palabras clave) | comparar palabras completas para el sentido | 13 de 14 | 14 de 14 | conservar |