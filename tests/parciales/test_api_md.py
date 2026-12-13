import generar_api_md as g
from ejemplos_api import EJEMPLOS
from servicio.main import app


def test_openapi_sin_problemas_de_documentacion():
    assert g.sin_ejemplos(app.openapi()) == []


def test_cada_ejemplo_tiene_titulo_y_operacion_real():
    rutas = set(app.openapi()["paths"])
    for e in EJEMPLOS:
        base = "/revisiones/{trace_id}" if e["ruta"].startswith("/revisiones/") else e["ruta"]
        assert e["titulo"] and base in rutas


def test_el_trace_id_queda_fijo():
    _, _, cuerpo = g.ejecutar(next(e for e in EJEMPLOS if e["id"] == "consulta-ok"), {})
    assert cuerpo["trace_id"] == g.TRACE_FIJO


def test_salud_sin_clave_dice_sin_clave():
    _, estado, cuerpo = g.ejecutar(next(e for e in EJEMPLOS if e["id"] == "salud-sin-clave"), {})
    assert estado == 200 and cuerpo["modelo"] == "sin clave"


def test_la_consulta_retenida_responde_202():
    _, estado, _ = g.ejecutar(next(e for e in EJEMPLOS if e["id"] == "consulta-retenida"), {})
    assert estado == 202


def test_aprobar_entrega_la_respuesta():
    _, estado, cuerpo = g.ejecutar(next(e for e in EJEMPLOS if e["id"] == "revision-aprobar"), {})
    assert estado == 200 and cuerpo["estado"] == "entregada"


def test_los_errores_tienen_la_forma_comun():
    for id_ in ("error-pregunta-corta", "error-revision-desconocida", "error-proveedor"):
        _, estado, cuerpo = g.ejecutar(next(e for e in EJEMPLOS if e["id"] == id_), {})
        assert estado >= 400 and {"codigo", "mensaje"} <= set(cuerpo)


def test_el_documento_generado_esta_al_dia():
    assert g.main(["--comprobar"]) == 0
