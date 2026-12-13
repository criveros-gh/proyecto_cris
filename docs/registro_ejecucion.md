# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-13 19:47:18 |
| Commit del código | 8481e7b (sin cambios) |
| Python | 3.10.12 |
| Imágenes | ninguna (procesos uvicorn locales, sin contenedores) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | interfaz/main.py, proceso uvicorn local (sin contenedor) |
| API HTTP | real | servicio/ (main, logica, errores) dentro de servicio_simulado.app_simulada |
| Servicio RAG | real | servicio_rag.py con el corpus real indexado en un directorio temporal |
| Embeddings y recuperación | simulado | DeterministicFakeEmbedding: vectores falsos, la búsqueda no es semántica |
| Modelo | simulado | ModeloFalso: respuesta fija, sin Gemini ni red ni clave |

## Resultados

- Escenarios: 18 de 18 cumplidos (por la interfaz; los de seguridad y errores del servicio, por la API).
- Pruebas automáticas: 152 pasan, 0 fallan.
- Ajustes: 3 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | compuesta | pasa |
| E-07 | fuera de alcance | pasa |
| E-08 | seguridad | pasa |
| E-09 | error esperado | pasa |
| E-10 | error esperado | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | error esperado | pasa |
| E-14 | error esperado | pasa |
| E-15 | error esperado | pasa |
| E-16 | control | pasa |
| E-17 | control | pasa |
| E-18 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La primera corrida dio 12 de 15: las tres fallas eran de la interfaz, que respondía `{"detail": ...}` ante una entrada inválida, una ruta inexistente o un método no permitido, mientras la API directa sí cumplía el formato uniforme de errores. Se corrigió en dos iteraciones, ambas conservadas, y una tercera agregó controles nuevos. La interfaz no reenvía la cabecera `X-Escenario`, por eso los escenarios de seguridad y de errores del servicio se envían directo a la API.

## Qué no se probó

El modelo real y la recuperación real. En esta ejecución el modelo es simulado (ModeloFalso, con una respuesta fija) y los embeddings son simulados (vectores falsos): las 18 respuestas no demuestran cómo se comporta Gemini ni la calidad de la búsqueda semántica. No hubo respaldo del modelo en esta ejecución. Tampoco se probó con más de un usuario a la vez ni dentro de contenedores; el arranque con Docker y el modelo real se comprobó aparte con `verificar_stack.py`.

## Siguiente paso

Repetir los escenarios de preguntas (E-01 a E-07) contra la API real con Gemini y el índice real, para medir lo que esta ejecución no mide: la calidad de las respuestas y de las fuentes.
