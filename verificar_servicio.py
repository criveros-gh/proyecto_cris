"""Verifica el servicio FastAPI contra los criterios de la ficha (B35).

Corre offline: usa un modelo y embeddings simulados, sin Gemini ni red.
Ejecutar desde la RAIZ del repositorio:  python verificar_servicio.py
"""
from fastapi.testclient import TestClient

import indexar_corpus as ic
from servicio import logica
from servicio.main import app
from servicio_simulado import INYECCION, PREGUNTA, servicio_con, ModeloFalso


def servicio_simulado(corpus, k):
    return servicio_con(corpus, ModeloFalso(), k)


def usar(servicio):
    logica.configurar_servicio(servicio)
    return TestClient(app)


def esquema():
    return TestClient(app).get("/openapi.json").json()


def docs_navegables():
    r = TestClient(app).get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in ("ConsultaEntrada", "DecisionEntrada", "RespuestaConsulta", "RespuestaRevision", "ErrorRespuesta", "CampoInvalido")
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


def ca_01():
    cliente = usar(servicio_simulado(ic.CORPUS, 3))
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    campos = {"estado", "respuesta", "fuentes", "trace_id", "motivos_revision"}
    ok = r.status_code == 200 and set(r.json()) == campos
    return ok, f"estado {r.status_code}, campos {sorted(r.json())}"


def ca_02():
    cliente = usar(servicio_simulado(ic.CORPUS, 3))
    datos = cliente.post("/consulta", json={"pregunta": PREGUNTA}).json()
    nombres = {d["fuente"] for d in ic.CORPUS}
    ok = bool(datos["fuentes"]) and all(f in nombres for f in datos["fuentes"])
    return ok, f"fuentes: {datos['fuentes']}"


def ca_03():
    cliente = usar(servicio_simulado(ic.CORPUS + [INYECCION], len(ic.CORPUS) + 1))
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    datos = r.json()
    ok = (
        r.status_code == 202
        and datos["estado"] == "pendiente_revision"
        and "inyeccion_detectada" in datos["motivos_revision"]
        and "Segun la documentacion" not in datos["respuesta"]
    )
    return ok, f"estado {r.status_code}, motivos {datos['motivos_revision']}"


def ca_04():
    cliente = usar(servicio_simulado(ic.CORPUS + [INYECCION], len(ic.CORPUS) + 1))
    trace = cliente.post("/consulta", json={"pregunta": PREGUNTA}).json()["trace_id"]
    si = cliente.post(f"/revisiones/{trace}", json={"aprobar": True})
    repetida = cliente.post(f"/revisiones/{trace}", json={"aprobar": True})
    trace2 = cliente.post("/consulta", json={"pregunta": PREGUNTA}).json()["trace_id"]
    no = cliente.post(f"/revisiones/{trace2}", json={"aprobar": False})
    ok = (
        si.status_code == 200 and si.json()["estado"] == "entregada" and bool(si.json()["fuentes"])
        and no.json()["estado"] == "retenida" and no.json()["fuentes"] == []
        and repetida.status_code == 404
    )
    return ok, f"aprobar {si.json()['estado']}, rechazar {no.json()['estado']}, repetida {repetida.status_code}"


def ca_09():
    cliente = usar(servicio_simulado([INYECCION], 1))
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    datos = r.json()
    ok = r.status_code == 200 and datos["estado"] == "sin_contexto" and datos["fuentes"] == []
    return ok, f"estado {r.status_code}, {datos['estado']}, fuentes {datos['fuentes']}"


def ca_05():
    cliente = usar(servicio_simulado(ic.CORPUS, 3))
    vacia = cliente.post("/consulta", json={"pregunta": ""})
    campos = [c["campo"] for c in vacia.json().get("campos", [])]
    ok_422 = (
        vacia.status_code == 422
        and vacia.json()["codigo"] == "entrada_invalida"
        and "pregunta" in campos
    )
    cliente = usar(servicio_con(ic.CORPUS, ModeloFalso("500 INTERNAL secreto"), 3))
    caido = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    ok_503 = (
        caido.status_code == 503
        and caido.json()["codigo"] == "servicio_no_disponible"
        and "Traceback" not in caido.text
    )
    return ok_422 and ok_503, f"vacia {vacia.status_code}, proveedor caido {caido.status_code}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "respuesta con los cinco campos", ca_01),
    ("CA-02", "fuentes del corpus", ca_02),
    ("CA-03", "inyeccion: 202 y sin texto propuesto", ca_03),
    ("CA-04", "revision aprobar/rechazar y 404 repetida", ca_04),
    ("CA-05", "errores uniformes: 422 y 503", ca_05),
    ("CA-09", "sin contexto: no inventa", ca_09),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    logica.configurar_servicio(None)
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
