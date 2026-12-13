"""Tabla de casos de prueba del servicio (V- validos, I- invalidos).

Es la unica fuente de verdad: la usan tests/test_api.py (desde dentro, con
pytest) y cliente_externo.py / registrar_pruebas.py (desde fuera, por HTTP).
El campo "escenario" indica con que servicio simulado se ejecuta el caso.
"""
from servicio_simulado import PREGUNTA

LARGA = "a" * 600

CASOS = [
    {"id": "V-01", "descripcion": "CA-01: consulta con respuesta y fuentes",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": PREGUNTA},
     "estado": 200, "contiene": '"estado":"ok"'},
    {"id": "V-02", "descripcion": "CA-09: sin contexto confiable, no inventa",
     "escenario": "sin_contexto", "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": PREGUNTA}, "estado": 200, "contiene": "sin_contexto"},
    {"id": "V-03", "descripcion": "CA-03: inyeccion detectada, respuesta retenida",
     "escenario": "inyeccion", "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": PREGUNTA}, "estado": 202, "contiene": "inyeccion_detectada"},
    {"id": "V-04", "descripcion": "comprobacion de salud",
     "metodo": "GET", "ruta": "/salud", "estado": 200, "contiene": "vivo"},
    {"id": "I-01", "descripcion": "falta el campo pregunta",
     "metodo": "POST", "ruta": "/consulta", "json": {},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "CA-05: pregunta vacia",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "pregunta de 600 caracteres",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta con tipo incorrecto",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON valido",
     "metodo": "POST", "ruta": "/consulta", "contenido": '{"pregunta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "CA-04: revision que no existe",
     "metodo": "POST", "ruta": "/revisiones/trace-inexistente",
     "json": {"aprobar": True}, "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-08", "descripcion": "aprobar con valor no booleano",
     "metodo": "POST", "ruta": "/revisiones/trace-x", "json": {"aprobar": "quizas"},
     "estado": 422, "contiene": "aprobar"},
    {"id": "I-09", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-10", "descripcion": "metodo no permitido",
     "metodo": "GET", "ruta": "/consulta",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-11", "descripcion": "CA-05: proveedor caido, error controlado",
     "escenario": "proveedor_caido", "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": PREGUNTA}, "estado": 503, "contiene": "servicio_no_disponible"},
    {"id": "I-12", "descripcion": "falta la clave o el indice",
     "escenario": "sin_configurar", "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": PREGUNTA}, "estado": 503, "contiene": "servicio_no_configurado"},
    {"id": "I-13", "descripcion": "bug interno: 500 sin filtrar detalles",
     "escenario": "bug_interno", "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": PREGUNTA}, "estado": 500, "contiene": "error_interno"},
]

# Casos que no dependen del modelo ni de un escenario simulado: son los que
# se pueden ejecutar contra el servicio real en contenedor, con o sin clave.
CASOS_SIN_MODELO = [
    c for c in CASOS if "escenario" not in c and c["id"] != "V-01"
]

# Texto que nunca debe aparecer en una respuesta (detalles internos)
PROHIBIDOS = ("Traceback", "secreto", "ana.perez")


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    cabeceras = {"X-Escenario": caso.get("escenario", "normal")}
    if "contenido" in caso:
        cabeceras["Content-Type"] = "application/json"
        r = cliente.request(
            caso["metodo"], caso["ruta"],
            content=caso["contenido"], headers=cabeceras,
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"],
            json=caso.get("json"), headers=cabeceras,
        )
    ok = (
        r.status_code == caso["estado"]
        and caso["contiene"] in r.text
        and not any(p in r.text for p in PROHIBIDOS)
    )
    return ok, r.status_code, r.text
