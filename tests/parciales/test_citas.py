"""Componente: contexto numerado y verificacion de citas (recuperacion)."""
from langchain_core.documents import Document

from recuperacion import formatear_contexto, verificar_citas

CITAS = {1: "a.md", 2: "b.md"}


def test_una_cita_existente_es_valida():
    validas, invalidas = verificar_citas("Segun [1], si.", CITAS)
    assert validas == {1: "a.md"} and invalidas == []


def test_una_cita_inventada_es_invalida():
    validas, invalidas = verificar_citas("Dice [99] que si.", CITAS)
    assert validas == {} and invalidas == [99]


def test_una_respuesta_sin_citas_no_tiene_nada_que_verificar():
    assert verificar_citas("Respuesta sin fuentes.", CITAS) == ({}, [])


def test_mezcla_de_validas_e_invalidas():
    validas, invalidas = verificar_citas("[1] y [2] pero tambien [7]", CITAS)
    assert set(validas) == {1, 2} and invalidas == [7]


def test_formatear_contexto_numera_desde_uno():
    docs = [
        Document(page_content="Uno.", metadata={"fuente": "a.md"}),
        Document(page_content="Dos.", metadata={}),
    ]
    contexto, citas = formatear_contexto(docs)
    assert contexto == "[1] Uno.\n\n[2] Dos."
    assert citas == {1: "a.md", 2: "desconocida"}


def test_contrato_validas_es_un_diccionario_e_invalidas_una_lista():
    for respuesta in ("", "[1]", "[99]", "[1] [99] [2]"):
        validas, invalidas = verificar_citas(respuesta, CITAS)
        assert isinstance(validas, dict) and isinstance(invalidas, list)
        assert all(isinstance(n, int) for n in invalidas)
        assert all(isinstance(f, str) for f in validas.values())
