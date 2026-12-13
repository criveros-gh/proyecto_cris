# Revisión del alcance
Revisor: Cris Riveros (autorrevisión)
Fecha: 2026-12-13

- Hallazgo 1 (criterio 4): ningún criterio cubre una pregunta que el corpus no responde, aunque RF-02 exige fuente en cada respuesta entregada.
  Decisión: aceptado. Cambio: se agregó CA-09 (sin contexto: HTTP 200, estado "sin_contexto", fuentes vacía) y H2 lo comprueba.

- Hallazgo 2 (criterio 5): H4 reúne pruebas, documentación y defensa en un solo hito de 6 h, difícil de comprobar.
  Decisión: rechazado. Motivo: se comprueba con CA-06 y CA-07 y se revisa al cierre de cada unidad; separarlo no cambia las horas.

- Hallazgo 3 (criterio 5): CA-08 (levantar con Docker en menos de 10 minutos) aún no tiene ninguna medición.
  Decisión: aplazado. Se mide al terminar H3, cuando exista el contenedor.
