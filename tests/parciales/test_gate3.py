import re
from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos():
    return {f: (3, 3) for f in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_toda_fuente_de_la_rubrica_tiene_comando_y_viceversa():
    usadas = {f for c in r.CRITERIOS for f in c["fuentes"]}
    usadas |= {f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]}
    assert usadas == set(g.FUENTES)


def test_cada_comando_apunta_a_un_archivo_que_existe():
    for nombre, (orden, _) in g.FUENTES.items():
        archivos = [a for a in orden if a.endswith(".py") and "/" not in a or a.startswith("tests/")]
        archivos = [a for a in archivos if not a.startswith(("/", "-"))]
        for a in archivos:
            assert Path(a).is_file(), f"{nombre}: no existe {a}"


def test_con_todo_perfecto_el_puntaje_es_cien():
    assert sum(p for _, p, _ in g.puntuar(perfectos())) == 100


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {f: v for f, v in perfectos().items()
                  if f not in ("readme", "transferencia")}
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_sin_docker_el_resultado_es_provisional_aunque_el_puntaje_sea_alto():
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"
    assert g.decidir(100.0, [], [])[0] == "APRUEBA"


def test_bajo_el_umbral_no_aprueba():
    assert g.decidir(59.9, [], [])[0] == "NO APRUEBA"


def test_la_nota_con_60_de_exigencia():
    assert g.nota(60) == 4.0
    assert g.nota(100) == 7.0
    assert g.nota(0) == 1.0


def test_leer_cifras_de_un_verificador_y_de_pytest():
    assert g.leer_cifras("x\n6 de 7 comprobaciones cumplidas", 1) == (6, 7)
    assert g.leer_cifras("7 de 7 comprobaciones cumplidas", 1) == (7, 8)
    assert g.leer_cifras("10 passed, 2 failed in 1s", 1, True) == (10, 12)
    assert g.leer_cifras("sin cuenta", 0) == (1, 1)
    assert g.leer_cifras("sin cuenta", 1) == (0, 1)


def test_la_primera_causa_incluye_las_lineas_de_continuacion():
    salida = "PASA  A\nFALLA B -> algo\n      sigue aqui\nPASA  C"
    assert g.primera_causa(salida, 1) == "B -> algo sigue aqui"


def test_los_entregables_existen():
    assert g.entregables_que_faltan() == []
