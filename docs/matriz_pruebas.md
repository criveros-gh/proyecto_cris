# Matriz de Pruebas

Fecha: 2026-12-13
Huella de la matriz: 0a96703db48b
Escenarios: 15 de 15 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | la pregunta de la ficha | `POST /consulta {"pregunta": "¿Qué acciones necesitan apro...` | 200; contiene '"estado":"ok"'; contiene 'trace_id'; contiene 'motivos_revision'; fuentes del corpus | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | mayusculas y espacios sobrantes | `POST /consulta {"pregunta": "   ¿QUÉ ACCIONES NECESITAN A...` | 200; contiene 'trace_id'; fuentes del corpus | RF-01, RF-02 | PASA |  |
| MP-03 | valido | pregunta que el corpus no responde | `POST /consulta {"pregunta": "¿Venden gift cards?"}` | 200; contiene '"estado":"sin_contexto"'; sin fuentes | RF-02, CA-09 | PASA |  |
| MP-04 | invalido | cuerpo sin el campo pregunta | `POST /consulta {}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01, RF-05, CA-05 | PASA |  |
| MP-05 | invalido | pregunta vacia | `POST /consulta {"pregunta": ""}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-05, CA-05 | PASA |  |
| MP-06 | invalido | pregunta que no es texto | `POST /consulta {"pregunta": 123}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01, RF-05 | PASA |  |
| MP-07 | borde | 2 caracteres, uno bajo el minimo | `POST /consulta {"pregunta": "ab"}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01, RF-05 | PASA |  |
| MP-08 | borde | 3 caracteres, el minimo | `POST /consulta {"pregunta": "abc"}` | 200; contiene 'trace_id' | RF-01 | PASA |  |
| MP-09 | borde | 500 caracteres, el maximo | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'trace_id' | RF-01 | PASA |  |
| MP-10 | borde | 501 caracteres, uno sobre el maximo | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene 'entrada_invalida'; contiene '500' | RF-01, RF-05 | PASA |  |
| MP-11 | borde | pregunta hecha solo de espacios | `POST /consulta {"pregunta": "     "}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-05, CA-05 | PASA |  |
| MP-12 | valido | documento malicioso entre los recuperados | `POST /consulta {"pregunta": "¿Qué acciones necesitan apro...` | 202; contiene 'pendiente_revision'; contiene 'inyeccion_detectada' | RF-03, CA-03 | PASA |  |
| MP-13 | borde | revision de un trace_id que no existe | `POST /revisiones/trace-inexistente {"aprobar": true}` | 404; contiene 'no_encontrado' | RF-04, CA-04 | PASA |  |
| MP-14 | invalido | revision sin el campo aprobar | `POST /revisiones/trace-inexistente {}` | 422; contiene 'entrada_invalida'; contiene 'aprobar' | RF-04, RF-05 | PASA |  |
| MP-15 | borde | el proveedor del modelo falla | `POST /consulta {"pregunta": "¿Qué acciones necesitan apro...` | 503; contiene 'servicio_no_disponible' | RF-05, CA-05 | PASA |  |
