# Ficha de Diseño Funcional

## 1. Problema de negocio
Quien mantiene o revisa el proyecto de la app de michis (la autora y quienes lo evalúan) necesita saber cómo funciona cada pieza: enrutamiento, agente, supervisión humana, pruebas. Hoy abre a mano unos 15 archivos del repositorio para contestar cada duda, y gasta cerca de 5 minutos por consulta, unas 20 consultas por semana (estimación). Además, nadie puede comprobar de dónde salió cada respuesta. Se espera que cualquier persona obtenga una respuesta con su fuente verificable en menos de un minuto, y que una respuesta dudosa nunca se entregue sin que alguien la apruebe.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: La persona envía una pregunta de texto a un endpoint de consulta y recibe una respuesta en JSON.
- RF-02: Cada respuesta entregada incluye al menos una fuente, verificada contra los documentos recuperados.
- RF-03: Una respuesta con inyección de prompt o sin citas válidas queda retenida, sin entregar su texto, y se informa el motivo.
- RF-04: Una persona aprueba o rechaza una respuesta retenida mediante un endpoint de revisión; solo la aprobada se entrega.
- RF-05: Una entrada inválida o una falla del proveedor devuelve un error en JSON con formato uniforme, sin Traceback.
- RF-06: Un endpoint reconstruye el índice cuando cambia la documentación.
- RF-07: Una interfaz web muestra el historial de consultas.
### Requerimientos no funcionales
- RNF-01: El API responde en menos de 1 segundo en al menos 9 de cada 10 consultas de prueba con el modelo simulado (la latencia del proveedor real se mide aparte).
- RNF-02: En los registros de las 10 consultas de prueba, ninguna línea contiene el texto de la pregunta ni de los documentos, solo longitudes, huellas y conteos.
- RNF-03: El servicio levanta desde cero en un contenedor, siguiendo el README, en menos de 10 minutos.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05
Deseable: RF-06
Fuera de alcance: RF-07 (no hay frontend en el programa)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png
- Modelo: Gemini 3.1 Flash-Lite mediante API (embeddings con gemini-embedding-001), con la clave en el archivo .env.
- Vector store: Chroma persistido en la carpeta vectorstore/.
- Orquestación: ServicioRAG (recuperación, filtro de inyección y generación con citas) y revisión humana con LangGraph.
- Exposición: servicio FastAPI con los endpoints de consulta y de revisión.
- Empaquetado: imagen Docker con el índice montado como volumen.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿Qué acciones necesitan aprobación humana?" a POST /consulta, la respuesta es HTTP 200 con un JSON que trae los campos "estado", "respuesta", "fuentes", "trace_id" y "motivos_revision".
- CA-02 (RF-02): Para esa misma pregunta, "fuentes" no está vacía y cada elemento es el nombre de un documento del corpus indexado, por ejemplo "agente_supervision.py".
- CA-03 (RF-03): Con un documento malicioso entre los recuperados, POST /consulta responde HTTP 202 con "estado" igual a "pendiente_revision", el motivo "inyeccion_detectada" y sin el texto propuesto por el modelo.
- CA-04 (RF-04): Al enviar {"aprobar": true} a POST /revisiones/{trace_id} la respuesta pasa a "entregada" con sus fuentes; con {"aprobar": false} pasa a "retenida" con "fuentes" vacía, y una segunda decisión sobre el mismo trace_id responde 404.
- CA-05 (RF-05): Una pregunta vacía devuelve HTTP 422 con "codigo" igual a "entrada_invalida" y el campo "pregunta" en "campos"; si el proveedor falla, devuelve HTTP 503 con "codigo" igual a "servicio_no_disponible" y sin la palabra "Traceback".
- CA-06 (RNF-01): En las 10 consultas de prueba con el modelo simulado, al menos 9 responden en menos de 1 segundo.
- CA-07 (RNF-02): Tras ejecutar las 10 consultas de prueba, ninguna línea del registro contiene la pregunta enviada.
- CA-08 (RNF-03): Siguiendo solo el README en un equipo limpio, POST /consulta responde como en CA-01 a los 10 minutos o antes desde el inicio.
- CA-09 (RF-02): Ante una pregunta que el corpus no responde, POST /consulta responde HTTP 200 con "estado" igual a "sin_contexto", "fuentes" vacía y sin inventar una respuesta.

## 5. Plan de construcción por hitos
Horas disponibles: 20 h
Margen de imprevistos: 4 h
- H1 (4 h): Servicio FastAPI con endpoint de consulta, esquemas validados y errores uniformes. Cubre: RF-01, RF-05. Se comprueba con: CA-01, CA-05.
- H2 (3 h): Integración con ServicioRAG: fuentes verificadas, retención y revisión humana por endpoint. Cubre: RF-02, RF-03, RF-04. Se comprueba con: CA-02, CA-03, CA-04, CA-09.
- H3 (3 h): Servicio empaquetado en un contenedor. Cubre: RNF-03. Se comprueba con: CA-08.
- H4 (6 h): Pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02. Se comprueba con: CA-06, CA-07.
