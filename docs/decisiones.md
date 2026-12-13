# Decisiones técnicas

Cada decisión dice qué se eligió, qué se descartó y qué cuesta. Las limitaciones que resultan de ellas están en `docs/limitaciones.md`.

## D-01. Recuperación vectorial con índice persistido
- **Estado:** vigente
- **Contexto:** las preguntas se escriben con otras palabras que los documentos ("quién aprueba" frente a "supervisión humana").
- **Decisión:** buscar por sentido con embeddings de Gemini y guardar el índice de Chroma en `vectorstore/`, versionado en git para que la imagen se construya desde un clon limpio.
- **Alternativas descartadas:** búsqueda por palabras clave, que falla con sinónimos; reconstruir el índice en cada arranque, que exige clave y red antes de poder responder.
- **Costo:** si cambia el corpus o el modelo de embeddings hay que reindexar, y con k=3 llegan fragmentos de más (precisión 0,306 medida).

## D-02. Modelo real solo con clave; dobles en las pruebas
- **Estado:** vigente
- **Contexto:** el servicio sin clave no puede responder de verdad.
- **Decisión:** sin clave la API responde 503 `servicio_no_configurado` y no contesta con otro modelo sin avisar; las pruebas usan embeddings y modelo falsos.
- **Alternativas descartadas:** un modelo de respaldo silencioso, que da respuestas de otra calidad sin que nadie lo sepa; pruebas contra la API real, que dependen de red, clave y cuota.
- **Costo:** sin clave el servicio real no sirve para demostrar nada; la demo usa el servicio simulado.

## D-03. Un contrato en cada borde
- **Estado:** vigente
- **Contexto:** la API recibe texto de quien sea.
- **Decisión:** pydantic valida cada entrada (3 a 500 caracteres, sin espacios sobrantes) y todos los errores tienen la forma `codigo`, `mensaje`, `campos`, sin repetir lo que envió quien consulta.
- **Alternativas descartadas:** validar a mano dentro de cada ruta; devolver el error por omisión del framework, que varía según la ruta.
- **Costo:** hay que mantener los esquemas y la documentación de errores al día (lo comprueba `generar_api_md.py --comprobar`).

## D-04. Defensa en capas y revisión humana
- **Estado:** vigente
- **Contexto:** una sola barrera de texto se evade con facilidad.
- **Decisión:** revisar la pregunta, los documentos recuperados y la salida, comprobar que cifras y archivos citados estén en los fragmentos y retener en revisión humana lo marcado.
- **Alternativas descartadas:** rechazar sin más lo sospechoso, que pierde preguntas legítimas; confiar solo en una instrucción al modelo.
- **Costo:** más respuestas quedan en revisión (202) y alguien tiene que mirarlas; las reglas son listas de palabras y tienen límites declarados.

## D-05. Dos contenedores
- **Estado:** vigente
- **Contexto:** la interfaz y la API tienen funciones distintas.
- **Decisión:** la interfaz solo llama a la API; no ve la clave ni el modelo.
- **Alternativas descartadas:** un solo contenedor con todo, que expone la clave a más código.
- **Costo:** dos imágenes que construir y dos puertos que publicar (8001 y 8080).

## D-06. Documentación de la API generada
- **Estado:** vigente
- **Contexto:** una referencia escrita a mano se desactualiza.
- **Decisión:** `docs/api.md` sale de ejecutar los ejemplos de `ejemplos_api.py` contra la API, y `python generar_api_md.py --comprobar` avisa si quedó vieja.
- **Alternativas descartadas:** escribir las respuestas a mano; confiar solo en `/docs` de FastAPI, que no está en el repositorio.
- **Costo:** hay que regenerar el archivo cuando cambia la API.
