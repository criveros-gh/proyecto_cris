"""Verifica que decisiones y limitaciones esten completas y respaldadas.

Uso: python verificar_decisiones.py
"""

import re
import sys
import textwrap
from pathlib import Path

import alucinaciones
import ataques
import riesgos

DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")
README = Path("README.md")
CAMPOS = ("Estado", "Contexto", "Decisión", "Alternativas descartadas", "Costo")
COLUMNAS = ["ID", "Qué no hace", "Origen", "Riesgo", "Efecto", "Qué se decidió"]


def leer(ruta):
    return ruta.read_text(encoding="utf-8") if ruta.exists() else ""


def decisiones_de(texto):
    partes = re.split(r"^## (D-\d+)\. .*$", texto, flags=re.M)
    return {partes[i]: partes[i + 1] for i in range(1, len(partes), 2)}


def filas_de(texto):
    filas = []
    for linea in texto.splitlines():
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 6 and celdas[0].startswith("LIM-"):
            filas.append(celdas)
    return filas


def declaradas():
    """Limitaciones que el codigo declara: {id corto: texto}."""
    d = {}
    for a in ataques.ATAQUES:
        h = a.get("hallazgo")
        if h and h.get("clasificacion") == "limitacion":
            d[a["id"]] = h["decision"]
    for s in alucinaciones.SONDAS:
        if s.get("decision"):
            d[s["id"]] = s["decision"]
    return d


def dec_1():
    d = decisiones_de(leer(DECISIONES))
    if len(d) < 5:
        return False, f"hay {len(d)} decisiones y se piden al menos 5"
    faltan = [f"{i} sin {c}" for i, t in d.items() for c in CAMPOS if f"**{c}:**" not in t]
    if faltan:
        return False, "; ".join(faltan)
    return True, f"{len(d)} decisiones con los {len(CAMPOS)} campos"


def dec_2():
    texto = leer(LIMITACIONES)
    cab = next((l for l in texto.splitlines() if l.startswith("| ID")), "")
    celdas = [c.strip() for c in cab.strip("|").split("|")]
    if celdas != COLUMNAS:
        return False, f"las columnas son {celdas}"
    filas = filas_de(texto)
    if not filas:
        return False, "la tabla no tiene filas LIM-xx de 6 columnas"
    vacias = [f[0] for f in filas if not all(f)]
    if vacias:
        return False, "celdas vacias en " + ", ".join(vacias)
    return True, f"{len(filas)} limitaciones con sus 6 columnas"


def dec_3():
    declarada = set(declaradas())
    escritas = {f[2] for f in filas_de(leer(LIMITACIONES))}
    problemas = [f"{i} se declara en el codigo y no esta en la tabla" for i in sorted(declarada - escritas)]
    problemas += [f"{i} esta en la tabla y el codigo no la declara" for i in sorted(escritas - declarada)]
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(declarada)} limitaciones declaradas, todas en la tabla"


def dec_4():
    existentes = set(decisiones_de(leer(DECISIONES)))
    citadas = set(re.findall(r"\bD-\d+\b", leer(LIMITACIONES)))
    for texto in declaradas().values():
        citadas |= set(re.findall(r"\bD-\d+\b", texto))
    faltan = sorted(citadas - existentes)
    if faltan:
        return False, "se citan decisiones que no existen: " + ", ".join(faltan)
    return True, f"{len(citadas)} decisiones citadas, todas existen"


def dec_5():
    por_id = {r["id"]: r for r in riesgos.RIESGOS}
    problemas = []
    for f in filas_de(leer(LIMITACIONES)):
        r = por_id.get(f[3])
        if r is None:
            problemas.append(f"{f[0]}: el riesgo {f[3]} no existe")
        elif r["estado"] not in ("parcial", "aceptada"):
            problemas.append(f"{f[0]}: {f[3]} esta {r['estado']}")
        elif f[2] not in r.get("limites", []):
            problemas.append(f"{f[0]}: {f[3]} no lista {f[2]} en sus limites")
    if problemas:
        return False, "; ".join(problemas)
    return True, "cada limitacion tiene un riesgo parcial o aceptado que la lista"


def dec_6():
    readme = leer(README)
    problemas = [f"el README no cita {i}" for i in decisiones_de(leer(DECISIONES)) if i not in readme]
    problemas += [f"el README no lista {f[0]}" for f in filas_de(leer(LIMITACIONES)) if f[0] not in readme]
    return (False, "; ".join(problemas)) if problemas else (True, "el README cita todas las decisiones y limitaciones")


def dec_7():
    readme = leer(README)
    falta = [r for r in ("docs/decisiones.md", "docs/limitaciones.md") if r not in readme]
    if falta:
        return False, "el README no enlaza " + ", ".join(falta)
    return True, "el README enlaza los dos documentos"


def main():
    comps = [("DEC-1", "decisiones", dec_1()), ("DEC-2", "tabla de limitaciones", dec_2()),
             ("DEC-3", "limitaciones del codigo", dec_3()), ("DEC-4", "decisiones citadas", dec_4()),
             ("DEC-5", "riesgos", dec_5()), ("DEC-6", "README completo", dec_6()),
             ("DEC-7", "enlaces", dec_7())]
    n = 0
    for id_, nombre, (ok, ev) in comps:
        n += ok
        print(textwrap.fill(f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {ev}", 70, subsequent_indent="      "))
    print(f"\n{n} de {len(comps)} comprobaciones cumplidas")
    return 0 if n == len(comps) else 1


if __name__ == "__main__":
    sys.exit(main())
