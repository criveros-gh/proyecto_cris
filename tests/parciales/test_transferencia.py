import pytest

import transferencia as t
import verificar_transferencia as v


@pytest.fixture
def datos(monkeypatch):
    monkeypatch.setattr(t, "LECTOR", "persona externa")
    monkeypatch.setattr(t, "PASADAS", [
        {"minutos": 40, "preguntas": 2, "tareas": ["instalar", "arrancar"]},
        {"minutos": 25, "preguntas": 0, "tareas": list(t.TAREAS)},
    ])
    monkeypatch.setattr(t, "OBSERVACIONES", [])


def test_sin_datos_reales_falla():
    ok, _ = v.tra_2() if not t.PASADAS else (False, "")
    assert not ok


def test_con_datos_completos_pasan_tareas_tiempo_y_preguntas(datos):
    assert v.tra_2()[0] and v.tra_3()[0] and v.tra_4()[0]


def test_pasar_de_la_meta_de_tiempo_falla(datos, monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [{"minutos": 90, "preguntas": 0, "tareas": list(t.TAREAS)}])
    assert not v.tra_3()[0]


def test_observacion_de_readme_sin_arreglo_falla(datos, monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES", [{"tarea": "arrancar", "que_paso": "x", "causa": "readme"}])
    assert not v.tra_5()[0]


def test_la_mejora_se_compara_con_la_pasada_anterior(datos):
    assert v.tra_6()[0]
