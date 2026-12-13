"""Escribe docs/prueba_transferencia.md a partir de transferencia.py.

Uso: python registrar_transferencia.py [--escribir]
"""

import hashlib
import json
import sys
from pathlib import Path

import transferencia as t

REGISTRO = Path("docs/prueba_transferencia.md")


def huella():
    datos = json.dumps(
        [t.LECTOR, t.META, t.PASADAS, t.OBSERVACIONES], sort_keys=True, ensure_ascii=False
    )
    return hashlib.sha256(datos.encode()).hexdigest()[:12]


def texto():
    if t.LECTOR is None or not t.PASADAS:
        raise SystemExit("faltan datos reales en transferencia.py: no se registra nada")
    lineas = [
        "# Prueba de transferencia", "",
        f"Lector: {t.LECTOR}", f"Huella de los datos: {huella()}",
        f"Meta: {t.META['minutos']} minutos y {t.META['preguntas']} preguntas.", "",
        "## Pasadas", "", "| Nº | Minutos | Preguntas | Tareas hechas |", "|----|---------|-----------|---------------|",
    ]
    for i, p in enumerate(t.PASADAS, 1):
        lineas.append(f"| {i} | {p['minutos']} | {p['preguntas']} | {', '.join(p['tareas'])} |")
    lineas += ["", "## Observaciones", "", "| Tarea | Qué pasó | Causa | Arreglo |", "|-------|----------|-------|---------|"]
    for o in t.OBSERVACIONES:
        lineas.append(f"| {o['tarea']} | {o['que_paso']} | {o['causa']} | {o.get('arreglo', '-')} |")
    return "\n".join(lineas) + "\n"


def main(argumentos):
    contenido = texto()
    if "--escribir" in argumentos:
        REGISTRO.write_text(contenido, encoding="utf-8")
        print(f"escrito {REGISTRO}")
    else:
        print(contenido)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
