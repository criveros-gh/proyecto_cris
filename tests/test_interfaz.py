"""La interfaz debe hablar el mismo formato de error que la API (RF-05).

No usa red: solo las rutas que la interfaz resuelve por si misma.
"""
import importlib.util
from pathlib import Path

from fastapi.testclient import TestClient

ruta = Path(__file__).resolve().parent.parent / "interfaz" / "main.py"
especificacion = importlib.util.spec_from_file_location("interfaz_main", ruta)
interfaz = importlib.util.module_from_spec(especificacion)
especificacion.loader.exec_module(interfaz)

cliente = TestClient(interfaz.app)


def test_sin_el_parametro_texto_el_error_es_uniforme():
    r = cliente.get("/preguntar")
    assert r.status_code == 422
    cuerpo = r.json()
    assert cuerpo["codigo"] == "entrada_invalida"
    assert cuerpo["campos"] == [{"campo": "texto", "problema": "Field required"}]


def test_ruta_inexistente_usa_el_formato_uniforme():
    r = cliente.get("/no-existe")
    assert r.status_code == 404
    assert r.json()["codigo"] == "no_encontrado"


def test_metodo_no_permitido_usa_el_formato_uniforme():
    r = cliente.post("/preguntar")
    assert r.status_code == 405
    assert r.json()["codigo"] == "metodo_no_permitido"
