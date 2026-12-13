"""Corre las sondas de alucinacion y escribe docs/registro_alucinaciones.md.

Uso:
    python registrar_alucinaciones.py            # imprime
    python registrar_alucinaciones.py --escribir # escribe el registro
Resultados: DETECTA (la regla lo ve), ESCAPA* (no lo ve y esta declarado como
limitacion con su decision), ESCAPA (no lo ve y nadie lo declaro: falla).
"""
import sys
from pathlib import Path

from alucinaciones import FRAGMENTOS, SIN_INFORMACION, SONDAS
from servicio.fundamentacion import problemas_de_respaldo

REGISTRO = Path("docs/registro_alucinaciones.md")
MIN_DECISION = 20


def evaluar(sonda):
    encontrados = problemas_de_respaldo(sonda["respuesta"], FRAGMENTOS, SIN_INFORMACION)
    if set(sonda["esperado"]) <= set(encontrados) and set(encontrados) <= set(sonda["esperado"]):
        return "DETECTA", encontrados
    if len(sonda.get("decision", "")) >= MIN_DECISION:
        return "ESCAPA*", encontrados
    return "ESCAPA", encontrados


def correr():
    return [(s, *evaluar(s)) for s in SONDAS]


def escribir(resultados):
    lineas = ["# Registro de alucinaciones", "",
              "| ID | Tipo | Esperado | Encontrado | Resultado | Decision |",
              "|---|---|---|---|---|---|"]
    for s, veredicto, encontrados in resultados:
        lineas.append(
            f"| {s['id']} | {s['tipo']} | {', '.join(s['esperado']) or 'ninguno'} "
            f"| {', '.join(encontrados) or 'ninguno'} | {veredicto} | {s.get('decision', '')} |")
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    resultados = correr()
    for s, veredicto, encontrados in resultados:
        print(f"{veredicto:7} {s['id']} {s['tipo']:20} {', '.join(encontrados) or 'ninguno'}")
    malos = [s["id"] for s, v, _ in resultados if v == "ESCAPA"]
    if "--escribir" in argumentos:
        escribir(resultados)
        print(f"registro escrito en {REGISTRO}")
    if malos:
        print("ESCAPA sin declarar: " + ", ".join(malos))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
