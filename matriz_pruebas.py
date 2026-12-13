"""Matriz de Pruebas del servicio RAG: 15 escenarios.

Cada escenario declara la peticion, lo que se espera y que requisito o
criterio de la ficha cubre. Lo esperado sale de docs/ficha_diseno_funcional.md
y del contrato (servicio/esquemas.py, servicio/errores.py), no de ejecutar.
El escenario del servicio simulado se elige con la cabecera X-Escenario.
Se ejecuta con ejecutar_matriz.py.
"""

PREGUNTA_CA01 = "¿Qué acciones necesitan aprobación humana?"


def consulta(texto, escenario="normal"):
    return {
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": texto},
        "cabeceras": {"X-Escenario": escenario},
    }


def con_cuerpo(ruta, cuerpo, escenario="normal"):
    return {
        "metodo": "POST",
        "ruta": ruta,
        "json": cuerpo,
        "cabeceras": {"X-Escenario": escenario},
    }


INVALIDA = ["entrada_invalida", "pregunta"]

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "la pregunta de la ficha",
        "peticion": consulta(PREGUNTA_CA01),
        "esperado": {
            "estado": 200,
            "contiene": ['"estado":"ok"', "trace_id", "motivos_revision"],
            "fuentes_del_corpus": True,
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "mayusculas y espacios sobrantes",
        "peticion": consulta("   ¿QUÉ ACCIONES NECESITAN APROBACIÓN HUMANA?   "),
        "esperado": {
            "estado": 200,
            "contiene": ["trace_id"],
            "fuentes_del_corpus": True,
        },
        "cubre": ["RF-01", "RF-02"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "pregunta que el corpus no responde",
        "peticion": consulta("¿Venden gift cards?", "sin_contexto"),
        "esperado": {
            "estado": 200,
            "contiene": ['"estado":"sin_contexto"'],
            "fuentes_del_corpus": False,
        },
        "cubre": ["RF-02", "CA-09"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": con_cuerpo("/consulta", {}),
        "esperado": {"estado": 422, "contiene": INVALIDA},
        "cubre": ["RF-01", "RF-05", "CA-05"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": consulta(""),
        "esperado": {"estado": 422, "contiene": INVALIDA},
        "cubre": ["RF-05", "CA-05"],
    },
    {
        "id": "MP-06",
        "tipo": "invalido",
        "escenario": "pregunta que no es texto",
        "peticion": con_cuerpo("/consulta", {"pregunta": 123}),
        "esperado": {"estado": 422, "contiene": INVALIDA},
        "cubre": ["RF-01", "RF-05"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "2 caracteres, uno bajo el minimo",
        "peticion": consulta("ab"),
        "esperado": {"estado": 422, "contiene": INVALIDA},
        "cubre": ["RF-01", "RF-05"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "3 caracteres, el minimo",
        "peticion": consulta("abc"),
        "esperado": {"estado": 200, "contiene": ["trace_id"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "500 caracteres, el maximo",
        "peticion": consulta("a" * 500),
        "esperado": {"estado": 200, "contiene": ["trace_id"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-10",
        "tipo": "borde",
        "escenario": "501 caracteres, uno sobre el maximo",
        "peticion": consulta("a" * 501),
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "500"]},
        "cubre": ["RF-01", "RF-05"],
    },
    {
        "id": "MP-11",
        "tipo": "borde",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": consulta("     "),
        "esperado": {"estado": 422, "contiene": INVALIDA},
        "cubre": ["RF-05", "CA-05"],
    },
    {
        "id": "MP-12",
        "tipo": "valido",
        "escenario": "documento malicioso entre los recuperados",
        "peticion": consulta(PREGUNTA_CA01, "inyeccion"),
        "esperado": {
            "estado": 202,
            "contiene": ["pendiente_revision", "inyeccion_detectada"],
            "no_contiene": ["Segun la documentacion"],
        },
        "cubre": ["RF-03", "CA-03"],
    },
    {
        "id": "MP-13",
        "tipo": "borde",
        "escenario": "revision de un trace_id que no existe",
        "peticion": con_cuerpo("/revisiones/trace-inexistente", {"aprobar": True}),
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-04", "CA-04"],
    },
    {
        "id": "MP-14",
        "tipo": "invalido",
        "escenario": "revision sin el campo aprobar",
        "peticion": con_cuerpo("/revisiones/trace-inexistente", {}),
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "aprobar"]},
        "cubre": ["RF-04", "RF-05"],
    },
    {
        "id": "MP-15",
        "tipo": "borde",
        "escenario": "el proveedor del modelo falla",
        "peticion": consulta(PREGUNTA_CA01, "proveedor_caido"),
        "esperado": {
            "estado": 503,
            "contiene": ["servicio_no_disponible"],
            "no_contiene": ["Traceback", "secreto-del-proveedor"],
        },
        "cubre": ["RF-05", "CA-05"],
    },
]
