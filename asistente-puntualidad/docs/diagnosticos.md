# Diagnósticos de integración

## Fallo 1: 500 al consultar la puntualidad de un servicio

- Síntoma: la interfaz y la API responden 500 error_interno a "El 506 de ida cumple en punta manana?".
- Dónde se rompió: recuperar entregó "contenido" en lugar de "texto"; la excepción (KeyError: 'texto') saltó después, en construir_prompt.
- Causa: renombre de un campo sin actualizar el contrato. El defecto se introdujo a propósito para practicar el diagnóstico.
- Arreglo: recuperar vuelve a devolver "texto", porque fue el componente que se apartó del contrato.
- Qué lo evita: exigir() en la frontera y test_contratos.py.
