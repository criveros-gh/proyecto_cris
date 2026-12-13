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
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
