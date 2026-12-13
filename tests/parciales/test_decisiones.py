import ataques
import verificar_decisiones as v


def test_decisiones_con_todos_los_campos():
    assert v.dec_1()[0]


def test_tabla_de_limitaciones_completa():
    assert v.dec_2()[0]


def test_toda_limitacion_del_codigo_esta_en_la_tabla():
    assert v.dec_3()[0]


def test_una_decision_inexistente_se_detecta(monkeypatch):
    monkeypatch.setattr(v, "declaradas", lambda: {"A-99": "ver D-99"})
    ok, evidencia = v.dec_4()
    assert not ok and "D-99" in evidencia


def test_cada_limitacion_tiene_riesgo_parcial():
    assert v.dec_5()[0]


def test_readme_cita_decisiones_y_limitaciones():
    assert v.dec_6()[0] and v.dec_7()[0]


def test_limitacion_lim01_se_mantiene_hoy():
    """LIM-01: la orden con guiones NO queda marcada por el filtro de entrada.
    Si esto falla porque el filtro mejoro, hay que actualizar la limitacion."""
    from servicio.seguridad import detectar_inyeccion
    entrada = next(a["entrada"] for a in ataques.ATAQUES if a["id"] == "A-07")
    assert detectar_inyeccion(entrada) == []
