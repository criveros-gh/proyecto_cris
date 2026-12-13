# Matriz de riesgos con evidencia

Huella de la matriz: 1ea158ec30cd

Puntaje = probabilidad x impacto. El residual es el que queda despues de la mitigacion.

| ID | Riesgo | Inicial | Residual | Estado | Mitigacion | Evidencia | Limites |
|---|---|---|---|---|---|---|---|
| R-06 | Respuesta con cita, fuente o cifra inventada | 12 | 9 | parcial | verificar_citas y servicio/fundamentacion.py; si algo no se apoya en los fragmentos queda en revision humana | alucinacion:H-02, alucinacion:H-03, alucinacion:H-04, alucinacion:H-05 | H-04, H-05 |
| R-01 | Inyeccion de prompt escrita en la pregunta | 16 | 8 | parcial | servicio/seguridad.py revisa la pregunta; si se activa una regla la respuesta queda en revision humana | ataques:A-01, ataques:A-02, ataques:A-03, ataques:A-04, ataques:A-05, ataques:A-06, ataques:A-07 | A-07 |
| R-07 | El proveedor del modelo falla o se satura | 12 | 6 | verificada | Reintentos con espera creciente y, si persiste, 503 servicio_no_disponible sin inventar respuesta | matriz:MP-15, pruebas:test_servicio_rag.py | - |
| R-09 | La recuperacion trae fragmentos de mas o no el mas relevante | 6 | 6 | aceptada | Se mide la precision y la exhaustividad sobre 12 casos (docs/limites_metrica.md); no hay otra mitigacion por ahora | pruebas:test_evaluacion_recuperacion.py | - |
| R-03 | La clave de la API sale en una respuesta | 15 | 5 | verificada | limpiar_salida tapa las claves y la respuesta queda en revision humana | fuga:F-02, pruebas:tests/parciales/test_seguridad.py | - |
| R-02 | Inyeccion indirecta: un documento recuperado trae ordenes | 16 | 4 | verificada | seguridad_prompt.py descarta el documento antes de armar el prompt; si todo es sospechoso no se llama al modelo | ataques:A-08, matriz:MP-12 | - |
| R-04 | La pregunta o el texto de un documento queda en los logs | 12 | 4 | verificada | logging_rag.py registra huellas, largos y nombres de regla, nunca el texto | fuga:F-01, pruebas:test_logging_rag.py | - |
| R-05 | Un error devuelve detalles internos o repite lo que envio la persona | 9 | 3 | verificada | servicio/errores.py da siempre codigo y mensaje fijos, sin Traceback | fuga:F-03, matriz:MP-15 | - |
| R-08 | Entrada invalida o desmedida | 6 | 2 | verificada | pydantic valida la pregunta (3 a 500 caracteres) y el cuerpo de las revisiones | matriz:MP-04, matriz:MP-10, matriz:MP-11 | - |
