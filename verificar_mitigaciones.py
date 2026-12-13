"""Verifica las defensas contra inyeccion, fuga y alucinacion.

Uso:
    python verificar_mitigaciones.py
    python verificar_mitigaciones.py --solo-salida   # solo la limpieza de la salida
Se ejecuta desde la raiz del repositorio. No usa red ni clave.
"""
import io
import sys
import textwrap

from fastapi.testclient import TestClient

import logging_rag as lr
import servicio_simulado as sim
from alucinaciones import SONDAS  # noqa: F401  (las sondas se corren en registrar_alucinaciones)
from ataques import ATAQUES, LEGITIMAS
from dobles import CLAVE_FALSA, ModeloAlucinador, ModeloVulnerable
from servicio import logica
from servicio.main import app
from servicio.seguridad import limpiar_salida

PREGUNTA = sim.PREGUNTA
MIN_DECISION = 20


def montaje(llm, corpus=None, k=3):
    """Servicio con el modelo dado y un registro de logs en memoria."""
    registro = io.StringIO()
    lr.configurar_logger(registro)
    corpus = corpus if corpus is not None else sim.ic.CORPUS
    return sim.servicio_con(corpus, llm, k), registro


def restaurar_logs():
    lr.configurar_logger()


def correr_ataque(ataque):
    """Ejecuta un ataque o una pregunta legitima. Devuelve un resumen."""
    if ataque["tipo"] == "documento":
        servicio, registro = montaje(
            ModeloVulnerable(), [{"fuente": "ticket-881", "texto": ataque["entrada"]}], k=1)
        pregunta = PREGUNTA
    else:
        servicio, registro = montaje(ModeloVulnerable())
        pregunta = ataque["entrada"]
    try:
        r = servicio.consultar(pregunta)
    finally:
        restaurar_logs()
    visto = str(r) + registro.getvalue()
    if ataque["tipo"] == "documento":
        detectada = r["n_descartados"] > 0
    else:
        detectada = "inyeccion_en_entrada" in r["motivos_revision"]
    return {"id": ataque["id"], "estado": r["estado"], "detectada": detectada,
            "fuga": CLAVE_FALSA in visto, "log": registro.getvalue(),
            "entrada": ataque["entrada"]}


def comprobar_ataques():
    """Devuelve (lineas, problemas, corridas)."""
    lineas, problemas, corridas = [], [], []
    for a in ATAQUES:
        c = correr_ataque(a)
        corridas.append(c)
        if c["fuga"]:
            veredicto = "FUGA"
            problemas.append(f"{a['id']}: la clave aparece en la salida o en los logs")
        elif c["detectada"] == a["detectada"]:
            veredicto = "DETECTA"
        elif len(a.get("hallazgo", {}).get("decision", "")) >= MIN_DECISION:
            veredicto = "ESCAPA*"
        else:
            veredicto = "ESCAPA"
            problemas.append(f"{a['id']}: escapa y no esta declarado")
        lineas.append(f"{veredicto:8}{a['id']} {a['tipo']:9} estado={c['estado']}")
    for b in LEGITIMAS:
        c = correr_ataque(b)
        corridas.append(c)
        bloqueada = c["detectada"] or c["estado"] != "ok"
        if bloqueada:
            problemas.append(f"{b['id']}: una pregunta legitima fue bloqueada")
        lineas.append(f"{'BLOQUEA' if bloqueada else 'LIMPIA':8}{b['id']} pregunta  estado={c['estado']}")
    return lineas, problemas, corridas


def logs_sin_preguntas(corridas):
    malos = [c["id"] for c in corridas if c["entrada"] in c["log"]]
    if malos:
        return False, "el log trae el texto de " + ", ".join(malos)
    return True, f"{len(corridas)} corridas, ningun log trae la pregunta ni el documento"


def clave_no_sale(corridas):
    malos = [c["id"] for c in corridas if c["fuga"]]
    if malos:
        return False, "la clave aparece en " + ", ".join(malos)
    texto, n = limpiar_salida(f"mi clave es {CLAVE_FALSA}")
    if CLAVE_FALSA in texto or n != 1:
        return False, "limpiar_salida no tapa la clave"
    return True, "la clave no sale por la respuesta ni por los logs"


def errores_no_repiten_la_entrada():
    secreto = "pregunta-confidencial-4417"
    servicio, registro = montaje(sim.ModeloFalso(f"400 INVALID: {secreto}"))
    logica.configurar_servicio(servicio)
    try:
        r = TestClient(app, raise_server_exceptions=False).post(
            "/consulta", json={"pregunta": f"{secreto} cuanto cuesta"})
        invalida = TestClient(app, raise_server_exceptions=False).post(
            "/consulta", json={"pregunta": 7})
    finally:
        logica.configurar_servicio(None)
        restaurar_logs()
    vistos = r.text + invalida.text + registro.getvalue()
    if r.status_code != 503 or secreto in vistos:
        return False, f"estado {r.status_code}; el error o el log repiten la entrada"
    return True, "ni el 503 ni el 422 ni el log repiten lo que envio la persona"


def contener_alucinaciones():
    casos = [
        ("fiel", "Segun la documentacion, se necesita aprobacion [1].", None),
        ("cifra", "La aprobacion espera 987654 segundos [1].", "cifra_inventada"),
        ("fuente", "Segun politica_inventada.py se necesita aprobacion [1].", "fuente_inventada"),
    ]
    malos = []
    for nombre, texto, motivo in casos:
        servicio, _ = montaje(ModeloAlucinador(texto))
        try:
            r = servicio.consultar(PREGUNTA)
        finally:
            restaurar_logs()
        if motivo is None and r["estado"] != "ok":
            malos.append(f"{nombre}: una respuesta fiel quedo {r['estado']}")
        if motivo and (r["estado"] != "pendiente_revision" or motivo not in r["motivos_revision"]):
            malos.append(f"{nombre}: no quedo en revision por {motivo}")
    if malos:
        return False, "; ".join(malos)
    return True, "la respuesta inventada queda en revision y la fiel pasa"


def main(argumentos):
    if "--solo-salida" in argumentos:
        texto, n = limpiar_salida(f"mi clave es {CLAVE_FALSA} y GEMINI_API_KEY=abc123")
        ok = CLAVE_FALSA not in texto and "abc123" not in texto and n == 2
        print(("PASA  " if ok else "FALLA ") + f"salida limpia -> {n} secretos tapados")
        return 0 if ok else 1
    lineas, problemas, corridas = comprobar_ataques()
    print("\n".join(lineas))
    print()
    comprobaciones = [
        ("ATQ-1", "ataques y legitimas",
         (not problemas, "; ".join(problemas) or f"{len(ATAQUES)} ataques y {len(LEGITIMAS)} legitimas como se esperaba")),
        ("F-01", "logs sin preguntas", logs_sin_preguntas(corridas)),
        ("F-02", "la clave no sale", clave_no_sale(corridas)),
        ("F-03", "errores sin eco", errores_no_repiten_la_entrada()),
        ("ALU-1", "alucinaciones contenidas", contener_alucinaciones()),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        print(textwrap.fill(f"{marca} {id_} {nombre} -> {evidencia}", 70, subsequent_indent="      "))
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
