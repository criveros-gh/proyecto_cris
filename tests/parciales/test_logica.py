"""Componente: adaptacion del servicio RAG a respuestas HTTP (servicio.logica)."""
import pytest

from servicio import logica
from servicio.errores import ErrorServicio

CAMPOS = {"estado", "respuesta", "fuentes", "trace_id", "motivos_revision"}


class ServicioFalso:
    """Doble de respuesta fija: no usa modelo, indice ni red."""

    def __init__(self, resultado):
        self.resultado = resultado

    def consultar(self, pregunta):
        return dict(self.resultado)

    def resolver_revision(self, pendiente, aprobar):
        return {
            "estado": "ok" if aprobar else "rechazada",
            "respuesta": pendiente["respuesta"] if aprobar else "No aprobada.",
            "fuentes": pendiente.get("fuentes", []),
        }


@pytest.fixture(autouse=True)
def servicio_limpio():
    logica.configurar_servicio(None)
    yield
    logica.configurar_servicio(None)


def usar(resultado):
    logica.configurar_servicio(ServicioFalso(resultado))


def test_una_respuesta_ok_se_entrega_con_200():
    usar({"estado": "ok", "respuesta": "Si.", "fuentes": ["a.md"], "trace_id": "t1"})
    status, cuerpo = logica.consultar("¿Plazo?")
    assert status == 200 and cuerpo["fuentes"] == ["a.md"]


def test_una_respuesta_en_revision_se_retiene_con_202():
    usar({
        "estado": "pendiente_revision", "respuesta": "Aviso.", "trace_id": "t2",
        "motivos_revision": ["inyeccion_detectada"],
    })
    status, cuerpo = logica.consultar("¿Plazo?")
    assert status == 202 and cuerpo["motivos_revision"] == ["inyeccion_detectada"]


def test_un_error_del_servicio_se_traduce_en_503_controlado():
    usar({"estado": "error", "respuesta": "", "trace_id": "t3"})
    with pytest.raises(ErrorServicio) as error:
        logica.consultar("¿Plazo?")
    assert error.value.estado == 503


def test_resolver_una_revision_la_libera_una_sola_vez():
    usar({"estado": "pendiente_revision", "respuesta": "Propuesta.", "trace_id": "t4"})
    logica.consultar("¿Plazo?")
    final = logica.resolver_revision("t4", True)
    assert final["estado"] == "ok" and final["respuesta"] == "Propuesta."
    with pytest.raises(logica.RevisionNoEncontrada):
        logica.resolver_revision("t4", True)


def test_contrato_el_cuerpo_siempre_trae_los_mismos_campos():
    base = {"respuesta": "Texto.", "trace_id": "t5"}
    for estado in ("ok", "sin_contexto", "pendiente_revision"):
        usar({**base, "estado": estado})
        _, cuerpo = logica.consultar("¿Plazo?")
        assert set(cuerpo) == CAMPOS
        assert isinstance(cuerpo["fuentes"], list)
        assert isinstance(cuerpo["motivos_revision"], list)
