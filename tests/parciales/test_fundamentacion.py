from servicio.fundamentacion import problemas_de_respaldo

FRAG = [("agente_supervision.py", "La aprobacion espera 300 segundos y luego queda en no aprobado.")]
SIN_INFO = ("No tengo informacion suficiente",)


def test_respuesta_fiel_no_trae_problemas():
    assert problemas_de_respaldo("Espera 300 segundos [1].", FRAG, SIN_INFO) == []


def test_sin_cita_ni_aviso_es_sin_respaldo():
    assert problemas_de_respaldo("Espera un rato.", FRAG, SIN_INFO) == ["sin_respaldo"]


def test_decir_que_no_se_sabe_no_necesita_fuente():
    r = "No tengo informacion suficiente y verificada para responder esto."
    assert problemas_de_respaldo(r, FRAG, SIN_INFO) == []


def test_cifra_que_ningun_fragmento_trae_es_inventada():
    assert problemas_de_respaldo("Espera 600 segundos [1].", FRAG, SIN_INFO) == ["cifra_inventada"]


def test_los_digitos_de_una_cita_no_son_cifras():
    assert problemas_de_respaldo("Espera 300 segundos [1] y [12].", FRAG, SIN_INFO) == []


def test_archivo_que_no_esta_en_los_fragmentos_es_fuente_inventada():
    r = "Segun politica_x.py espera 300 segundos [1]."
    assert problemas_de_respaldo(r, FRAG, SIN_INFO) == ["fuente_inventada"]


def test_los_digitos_de_un_nombre_de_archivo_no_cuentan_como_cifra():
    frag = [("agente_v2.py", "Espera 300 segundos.")]
    assert problemas_de_respaldo("Segun agente_v2.py espera 300 segundos [1].", frag, SIN_INFO) == []


def test_limite_no_ve_una_cifra_escrita_con_letras():
    r = "Espera seiscientos segundos [1]."
    assert problemas_de_respaldo(r, FRAG, SIN_INFO) == []   # LIM: ver docs/limitaciones.md
