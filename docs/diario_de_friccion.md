# Diario de fricción

Cada fila es un momento en que alguien que no conocía el proyecto tenía que detenerse o adivinar.
Origen honesto de las filas: salen de lo que se encontró al revisar y ejecutar este repositorio. Las filas 5 y 12 las vivió Cris al ejecutarlo en su Mac; la 3 se comprobó corriendo pytest sin argumentos; las demás las encontró Claude al comparar el README anterior con el código. No es un recorrido a ciegas de una persona externa: ese lo hace la prueba de transferencia (docs/prueba_transferencia.md).

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La raíz tiene más de cien entradas y ninguna guía de cuál importa. | Qué hay en cada carpeta. | Estructura |
| 2 | El README no decía si hace falta Docker ni la versión de Python, y mencionaba Python 3.10 mientras el Dockerfile usa 3.14. | Lo que hay que tener antes de empezar, con la versión de la imagen. | Requisitos |
| 3 | Un pytest sin argumentos falló al recoger prompts/test_consistencia.py, que llama a la API de Gemini al importarse (TimeoutError). | El comando de pruebas correcto y qué cubre. | Pruebas |
| 4 | Hay dos archivos de requisitos y nada dice cuál instalar para correr las pruebas. | Qué archivo instalar y para qué. | Instalación |
| 5 | Con el entorno virtual sin activar, python verificar_stack.py dijo No module named httpx2. | Crear y activar el entorno antes de instalar. | Instalación |
| 6 | Sin Docker no se sabe cómo arrancar la API; el puerto 8000 del contenedor se publica como 8001 y eso solo se ve en compose.yaml. | El comando para arrancar sin contenedor y qué puerto usar. | Cómo arrancar |
| 7 | /salud responde vivo y sin clave, y no se sabe si es un error. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 8 | El archivo .env.example está oculto y la tabla de variables no decía el valor por omisión de cada una. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 9 | POST /consultas da 404 (la ruta es /consulta, en singular) y enviar question en vez de pregunta da 422. | Las operaciones, su ruta y el cuerpo de cada una. | Descripción |
| 10 | Una consulta con inyección da 202 pendiente_revision y una sin clave da 503 servicio_no_configurado; nada explicaba los estados ni la ruta /revisiones. | Qué devuelve cada operación y qué significa cada estado. | Descripción |
| 11 | Los tests usan embeddings y modelo falsos y vectorstore/ está en git, y nada explica por qué. | Por qué se decidió así y qué cuesta. | Decisiones |
| 12 | Con el puerto 8000 ocupado por otro proyecto de Docker hubo que publicar la API en el 8001. | Qué hacer cuando un puerto está ocupado. | Problemas frecuentes |
| 13 | Una orden escrita con guiones y una cifra escrita en letras pasan los filtros, y el README no lo decía. | Lo que se sabe que no hace bien. | Limitaciones |
