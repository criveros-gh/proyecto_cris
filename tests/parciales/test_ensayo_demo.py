import ensayo_demo as e


def paso(**cambios):
    base = {"estado": 200, "contiene": ["ok"]}
    return {**base, **cambios}


def test_un_paso_con_lo_esperado_pasa():
    ok, _ = e.evaluar(paso(), 200, "todo ok", 0.1)
    assert ok


def test_otro_estado_falla():
    ok, evidencia = e.evaluar(paso(), 500, "ok", 0.1)
    assert not ok and "500" in evidencia


def test_un_texto_ausente_falla():
    ok, evidencia = e.evaluar(paso(), 200, "nada", 0.1)
    assert not ok and "ok" in evidencia


def test_una_respuesta_lenta_falla():
    ok, _ = e.evaluar(paso(), 200, "ok", 5.0)
    assert not ok


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_los_pasos_tienen_id_unico_y_servidor_conocido():
    ids = [p["id"] for p in e.PASOS]
    assert len(ids) == len(set(ids)) == 7
    assert all(p["servidor"] in e.PUERTOS for p in e.PASOS)


def test_el_trace_id_del_respaldo_queda_fijo():
    assert e.TRACE.sub(e.TRACE_FIJO, "x trace-0a1b2c3d y") == "x trace-1a2b3c4d y"


def test_la_huella_cambia_si_cambia_una_respuesta():
    a = [[200, "x"]]
    b = [[200, "y"]]
    assert e.huella(a) != e.huella(b)
