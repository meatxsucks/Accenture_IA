# Diario de fricción del caso modelo

Proyecto seguido: asistente-ajeno, clon de asistente-puntualidad con un README de seis líneas.
Cada fila es un momento en que me detuve o tuve que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La carpeta tiene 31 entradas: verificadores, matrices, ataques y registros mezclados con "servicio". Ninguna guía de cuál importa. | Qué hay en cada carpeta. | Estructura |
| 2 | El README solo decía "docker compose up". Con el python3 del Mac (3.9), pip dijo "No matching distribution found for fastapi==0.143.0". Nada decía qué versión de Python ni qué puertos. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Con un entorno nuevo, pytest dijo "No module named pytest". | Los pasos de instalación. | Instalación |
| 4 | Instalé pytest a mano y falló por httpx2. Hay dos archivos de requisitos y nada dice cuál. | Qué archivo instalar y para qué. | Instalación |
| 5 | Sin Docker no supe cómo arrancar. Lo encontré leyendo la última línea del Dockerfile. | El comando para arrancar sin contenedor. | Cómo arrancar |
| 6 | "/salud" respondió "modelo": "sin clave" y no supe si era un error. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 7 | El archivo ".env.example" estaba oculto y ninguna variable estaba explicada en el README. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 8 | No supe qué enviar a "/consultas": usé "question" y dio 422. Sin la cabecera Content-Type, el 422 hablaba de un objeto inválido. | Las operaciones y el cuerpo de cada una. | Descripción |
| 9 | "/servicios/210/cumplimiento" dio 404 "No hay datos". Nada decía qué servicios y franjas tienen datos: el 210 solo los tiene en la punta tarde. | Qué datos tiene el servicio. | Descripción |
| 10 | "¿Pasaron 506 personas hoy?" respondió con el cumplimiento del servicio 506. No supe si era un error. | Lo que se sabe que no hace bien. | Limitaciones |
| 11 | Las respuestas salían siempre con la misma frase y "/salud" decía "sin clave". Nada explicaba si había un modelo de verdad ni por qué. | Por qué el modelo es simulado. | Decisiones |
| 12 | Con el puerto 8000 ocupado, uvicorn dijo "address already in use". En Mac, con Docker en el 8000, uvicorn arrancó igual y quedaron dos servicios en el mismo puerto. | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |
