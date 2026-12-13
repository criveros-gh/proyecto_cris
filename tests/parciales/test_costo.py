"""Componente: calculo del costo de una consulta (registro_rag)."""
import pytest

from registro_rag import calcular_costo


def test_costo_de_mil_tokens_de_entrada_y_mil_de_salida():
    tokens = {"input_tokens": 1000, "output_tokens": 1000}
    assert calcular_costo(tokens, 0.1, 0.4) == pytest.approx(0.5)


def test_la_entrada_y_la_salida_tienen_su_propia_tarifa():
    assert calcular_costo({"input_tokens": 2000, "output_tokens": 0}, 0.1, 0.4) == (
        pytest.approx(0.2)
    )
    assert calcular_costo({"input_tokens": 0, "output_tokens": 2000}, 0.1, 0.4) == (
        pytest.approx(0.8)
    )


def test_sin_tokens_no_hay_costo():
    assert calcular_costo(None, 0.1, 0.4) is None
    assert calcular_costo({}, 0.1, 0.4) is None


def test_cero_tokens_cuestan_cero():
    assert calcular_costo({"input_tokens": 0, "output_tokens": 0}, 0.1, 0.4) == 0


def test_contrato_el_costo_es_un_numero_o_none():
    for tokens in (None, {}, {"input_tokens": 299, "output_tokens": 21}):
        costo = calcular_costo(tokens, 0.0001, 0.0004)
        assert costo is None or isinstance(costo, float)
