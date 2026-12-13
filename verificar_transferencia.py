"""Verifica la prueba de transferencia.

Uso: python verificar_transferencia.py
Falla mientras no haya una prueba real registrada: es lo esperado.
"""

import sys
import textwrap

import registrar_transferencia as r
import transferencia as t


def tra_1():
    if not r.REGISTRO.exists():
        return False, "no existe docs/prueba_transferencia.md"
    if f"Huella de los datos: {r.huella()}" not in r.REGISTRO.read_text(encoding="utf-8"):
        return False, "el registro no coincide con transferencia.py: ejecuta registrar_transferencia.py --escribir"
    return True, "el registro coincide con los datos"


def tra_2():
    if not t.LECTOR or not t.PASADAS:
        return False, "no hay lector ni pasadas registradas: falta hacer la prueba con una persona real"
    hechas = set(t.PASADAS[-1]["tareas"])
    falta = [x for x in t.TAREAS if x not in hechas]
    if falta:
        return False, "la ultima pasada no completo: " + ", ".join(falta)
    return True, f"{len(t.PASADAS)} pasadas; la ultima hizo las {len(t.TAREAS)} tareas"


def tra_3():
    if not t.PASADAS:
        return False, "sin pasadas"
    m = t.PASADAS[-1]["minutos"]
    return m <= t.META["minutos"], f"{m} minutos (meta {t.META['minutos']})"


def tra_4():
    if not t.PASADAS:
        return False, "sin pasadas"
    q = t.PASADAS[-1]["preguntas"]
    return q <= t.META["preguntas"], f"{q} preguntas (meta {t.META['preguntas']})"


def tra_5():
    malas = []
    for o in t.OBSERVACIONES:
        if o.get("causa") not in t.CAUSAS:
            malas.append(f"{o.get('tarea')}: causa invalida")
        elif o["causa"] in ("readme", "api") and not o.get("arreglo"):
            malas.append(f"{o['tarea']}: causa {o['causa']} sin arreglo")
    if malas:
        return False, "; ".join(malas)
    return True, f"{len(t.OBSERVACIONES)} observaciones, las del README o la API con su arreglo"


def tra_6():
    if len(t.PASADAS) < 2:
        return False, "hace falta una segunda pasada que muestre que los arreglos sirvieron"
    a, b = t.PASADAS[-2], t.PASADAS[-1]
    return b["minutos"] <= a["minutos"] and b["preguntas"] <= a["preguntas"], \
        f"pasada anterior {a['minutos']} min / {a['preguntas']} preg; ultima {b['minutos']} min / {b['preguntas']} preg"


def main():
    comps = [(f"TRA-{i}", n, f()) for i, (n, f) in enumerate(
        [("registro", tra_1), ("tareas", tra_2), ("tiempo", tra_3), ("preguntas", tra_4),
         ("observaciones", tra_5), ("mejora", tra_6)], 1)]
    n = 0
    for id_, nombre, (ok, ev) in comps:
        n += ok
        print(textwrap.fill(f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {ev}", 70, subsequent_indent="      "))
    print(f"\n{n} de {len(comps)} comprobaciones cumplidas")
    return 0 if n == len(comps) else 1


if __name__ == "__main__":
    sys.exit(main())
