# Límites de autonomía: agente de envíos

Código: `src/agente/agente.py` y `src/agente/herramientas.py`.

## Herramientas y nivel de riesgo

| Herramienta | Riesgo | Por qué |
|---|---|---|
| `consultar_estado_envio_con_historial` | Bajo | Solo lee información, no modifica nada. |
| `calcular_costo_envio` | Bajo | Solo calcula, no ejecuta ninguna acción externa. |
| `reagendar_envio` | Medio | Modifica la fecha de entrega, pero se puede revertir reagendando de nuevo. |
| `generar_reembolso` | Alto | Mueve dinero de forma irreversible. |

Los datos son simulados: los cambios viven en memoria y se pierden al cerrar el programa.

## Herramientas que requieren aprobación humana

- `generar_reembolso`: llama a `esperar_aprobacion` antes de ejecutar. Solo `s` aprueba;
  cualquier otra respuesta, o 5 minutos sin contestar, rechaza el reembolso.

Las demás no piden aprobación: las de riesgo bajo no cambian nada y `reagendar_envio`
se puede deshacer. Pedir aprobación para todo haría que se apruebe sin leer.

## Reembolso de un pedido en tránsito

Si piden un reembolso de un pedido que sigue en tránsito, el mensaje de sistema indica al
agente que ofrezca primero reagendar la entrega. La persona decide:

| Respuesta | Qué hace el agente | Riesgo |
|---|---|---|
| Acepta reagendar e indica la fecha | `reagendar_envio` | Medio |
| Insiste en el reembolso | `generar_reembolso`, que pide la aprobación (s/n) | Alto |

Son dos decisiones distintas: el cliente elige en la conversación y el supervisor aprueba
el reembolso. La oferta de reagendar depende del mensaje de sistema, no del código: el
modelo podría no seguirla. La aprobación sí está en el código.

Para probar ambos casos se ejecuta `python src/agente/agente.py` dos veces y se responde
distinto en el tercer mensaje.

## Revisión de trazas

Cada interacción se guarda en `trazas_agente.jsonl` (no se sube al repositorio).

- Frecuencia: semanal, una muestra de las consultas de riesgo bajo y medio. Todas las
  que usen `generar_reembolso`.
- Qué se busca:
  - La misma herramienta dos veces seguidas (`marcar_repeticiones_sospechosas`).
  - Reembolsos sin aprobación.
  - Reagendamientos que el usuario no pidió, o con una fecha distinta a la pedida.
  - Respuestas que afirman algo que ninguna herramienta devolvió.

## Qué hacer ante un comportamiento inesperado

1. Quitar la herramienta afectada de la lista `herramientas` en `agente.py`.
2. Revisar en la traza la entrada, los argumentos y la respuesta.
3. Revertir lo que se pueda (reagendar a la fecha anterior). Un reembolso no se revierte:
   avisar al supervisor.
4. Ajustar la descripción de la herramienta o el mensaje de sistema.
5. Repetir el caso y correr `python tests/test_agente.py` antes de volver a activarla.

## Limitaciones conocidas

- El registro de aprobaciones (`registro_aprobaciones`) vive solo en memoria. La traza
  guarda el resultado del reembolso, pero no la aprobación como dato aparte.
- A veces el modelo pide confirmación por escrito en vez de llamar a `generar_reembolso`;
  en ese caso no se ejecuta ningún reembolso.
