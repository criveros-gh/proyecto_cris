# Registro de pruebas de la API
Fecha: 2026-12-13
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2; servicio simulado, sin Gemini)
Resultado: 17 de 17 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01: consulta con respuesta y fuentes | POST /consulta {"pregunta": "¿Qué acciones necesitan ap... | 200 | 200 | PASA |
| V-02 | CA-09: sin contexto confiable, no inventa | POST /consulta {"pregunta": "¿Qué acciones necesitan ap... | 200 | 200 | PASA |
| V-03 | CA-03: inyeccion detectada, respuesta retenida | POST /consulta {"pregunta": "¿Qué acciones necesitan ap... | 202 | 202 | PASA |
| V-04 | comprobacion de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consulta {} | 422 | 422 | PASA |
| I-02 | CA-05: pregunta vacia | POST /consulta {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consulta {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consulta {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consulta {"pregunta":  | 422 | 422 | PASA |
| I-07 | CA-04: revision que no existe | POST /revisiones/trace-inexistente {"aprobar": true} | 404 | 404 | PASA |
| I-08 | aprobar con valor no booleano | POST /revisiones/trace-x {"aprobar": "quizas"} | 422 | 422 | PASA |
| I-09 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
| I-10 | metodo no permitido | GET /consulta | 405 | 405 | PASA |
| I-11 | CA-05: proveedor caido, error controlado | POST /consulta {"pregunta": "¿Qué acciones necesitan ap... | 503 | 503 | PASA |
| I-12 | falta la clave o el indice | POST /consulta {"pregunta": "¿Qué acciones necesitan ap... | 503 | 503 | PASA |
| I-13 | bug interno: 500 sin filtrar detalles | POST /consulta {"pregunta": "¿Qué acciones necesitan ap... | 500 | 500 | PASA |
