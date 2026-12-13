# Bitácora de ajustes

Cada fila se anotó al terminar su iteración, con las cifras medidas en ese momento.
Medición: `python ejecutar_escenarios.py` contra la API simulada y la interfaz (ver la cabecera de `ejecutar_escenarios.py`).

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-13: la interfaz sin el parámetro `texto` responde `{"detail": ...}`, no el formato uniforme | componente (interfaz) | agregar un manejador de `RequestValidationError` en `interfaz/main.py` | 12 de 15 | 13 de 15 | conservar |
| 2 | E-14 y E-15: ruta inexistente y método no permitido en la interfaz responden `{"detail": ...}` | componente (interfaz) | agregar un manejador de `StarletteHTTPException` con los códigos `no_encontrado` y `metodo_no_permitido` | 13 de 15 | 15 de 15 | conservar |
| 3 | nada falló: se agregan controles nuevos (E-16, E-17, E-18) con rutas y entradas que no se usaron para ajustar | configuración (escenarios) | agregar 3 escenarios de control, sin cambio de código | 15 de 15 | 18 de 18 | conservar |
