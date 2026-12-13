"""Verifica la matriz de riesgos: que cada evidencia exista y se cumpla.

Uso:
    python verificar_riesgos.py
Se ejecuta desde la raiz del repositorio.
"""
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import riesgos
from alucinaciones import SONDAS
from ataques import ATAQUES
from ejecutar_matriz import abrir_cliente, cargar, ejecutar
from registrar_alucinaciones import evaluar
from verificar_mitigaciones import (
    clave_no_sale, comprobar_ataques, errores_no_repiten_la_entrada, logs_sin_preguntas)

CAMPOS = ("id", "riesgo", "probabilidad", "impacto", "mitigacion", "evidencia",
          "estado", "residual", "limites", "nota")
ALTO = 9
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")


def _entero(v):
    return isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 5


def estructura():
    malos, vistos = [], set()
    for r in riesgos.RIESGOS:
        faltan = [c for c in CAMPOS if c not in r]
        if faltan:
            malos.append(f"{r.get('id', '?')}: faltan {faltan}")
            continue
        if r["id"] in vistos:
            malos.append(f"{r['id']} repetido")
        vistos.add(r["id"])
        if not (_entero(r["probabilidad"]) and _entero(r["impacto"])
                and _entero(r["residual"].get("probabilidad")) and _entero(r["residual"].get("impacto"))):
            malos.append(f"{r['id']}: probabilidad e impacto deben ser enteros de 1 a 5")
        if r["estado"] not in riesgos.ESTADOS:
            malos.append(f"{r['id']}: estado {r['estado']!r}")
        if not r["evidencia"]:
            malos.append(f"{r['id']}: sin evidencia")
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(riesgos.RIESGOS)} riesgos completos"


def residual_coherente():
    malos = []
    for r in riesgos.RIESGOS:
        ini = riesgos.puntaje(r["probabilidad"], r["impacto"])
        res = riesgos.puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])
        if res > ini:
            malos.append(f"{r['id']}: el residual {res} supera al inicial {ini}")
        elif r["estado"] != "aceptada" and res == ini:
            malos.append(f"{r['id']}: dice mitigar pero el residual no baja")
        elif r["estado"] == "aceptada" and res != ini:
            malos.append(f"{r['id']}: esta aceptada y el residual cambia")
    if malos:
        return False, "; ".join(malos)
    return True, "ninguna mitigacion sube ni deja igual el riesgo (salvo los aceptados)"


def evidencias():
    """Ejecuta cada evidencia. Devuelve (ok, texto)."""
    _, _, corridas = comprobar_ataques()
    por_ataque = {c["id"]: c for c in corridas}
    ataques = {a["id"]: a for a in ATAQUES}
    sondas = {s["id"]: s for s in SONDAS}
    matriz = cargar("matriz_pruebas")
    pasan = {x["id"] for x in ejecutar(abrir_cliente(), matriz) if x["resultado"] == "PASA"}
    fugas = {"F-01": logs_sin_preguntas(corridas), "F-02": clave_no_sale(corridas),
             "F-03": errores_no_repiten_la_entrada()}
    malos, total = [], 0
    for r in riesgos.RIESGOS:
        for ev in r["evidencia"]:
            total += 1
            tipo, _, nombre = ev.partition(":")
            if tipo == "ataques":
                a, c = ataques.get(nombre), por_ataque.get(nombre)
                if not a or not c:
                    malos.append(f"{ev}: no existe")
                elif c["fuga"]:
                    malos.append(f"{ev}: hay fuga")
                elif c["detectada"] != a["detectada"] and not a.get("hallazgo"):
                    malos.append(f"{ev}: escapa sin declarar")
            elif tipo == "fuga":
                if nombre not in fugas or not fugas[nombre][0]:
                    malos.append(f"{ev}: no se cumple")
            elif tipo == "alucinacion":
                s = sondas.get(nombre)
                if not s or evaluar(s)[0] == "ESCAPA":
                    malos.append(f"{ev}: no existe o escapa sin declarar")
            elif tipo == "matriz":
                if nombre not in pasan:
                    malos.append(f"{ev}: el escenario no pasa")
            elif tipo == "pruebas":
                if not Path(nombre).is_file():
                    malos.append(f"{ev}: no existe el archivo")
                else:
                    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", nombre],
                                       capture_output=True, text=True)
                    if p.returncode != 0:
                        malos.append(f"{ev}: las pruebas fallan")
            else:
                malos.append(f"{ev}: tipo {tipo!r} desconocido")
    if malos:
        return False, "; ".join(malos)
    return True, f"{total} evidencias, todas como se declaro"


def limitaciones_cubiertas():
    declaradas = {a["id"] for a in ATAQUES if a.get("hallazgo", {}).get("clasificacion") == "limitacion"}
    declaradas |= {s["id"] for s in SONDAS if "decision" in s}
    declaradas |= {e["id"] for e in cargar("matriz_pruebas")
                   if e.get("hallazgo", {}).get("clasificacion") == "limitacion"}
    cubiertas = {l for r in riesgos.RIESGOS for l in r["limites"]}
    malos = [f"{d} no esta en ningun riesgo" for d in sorted(declaradas - cubiertas)]
    malos += [f"{c} figura en un riesgo y nadie la declara" for c in sorted(cubiertas - declaradas)]
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(declaradas)} limitaciones, cada una cubierta por un riesgo"


def supervision():
    malos = []
    for r in riesgos.RIESGOS:
        res = riesgos.puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])
        if res >= ALTO and r["estado"] != "verificada" and len(r.get("supervision", "")) < 20:
            malos.append(f"{r['id']}: residual {res} sin supervision")
    if malos:
        return False, "; ".join(malos)
    return True, "los riesgos altos que quedan tienen supervision"


def registro_vigente():
    try:
        texto = riesgos.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {riesgos.REGISTRO}"
    m = HUELLA.search(texto)
    if not m:
        return False, "el registro no trae huella"
    if m.group(1) != riesgos.huella():
        return False, f"huella {m.group(1)}, la matriz es {riesgos.huella()}"
    return True, f"registro de la matriz {m.group(1)}"


def main():
    comprobaciones = [
        ("RIE-1", "estructura", estructura()),
        ("RIE-2", "residual coherente", residual_coherente()),
        ("RIE-3", "evidencia", evidencias()),
        ("RIE-4", "limitaciones", limitaciones_cubiertas()),
        ("RIE-5", "supervision", supervision()),
        ("RIE-6", "registro vigente", registro_vigente()),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        print(textwrap.fill(f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}", 70,
                            subsequent_indent="      "))
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
