"""Matriz de riesgos con evidencia ejecutable.

Cada riesgo dice como se mitiga y que prueba lo demuestra. La evidencia se
escribe "tipo:nombre" y verificar_riesgos.py la ejecuta:
  ataques:A-01       ataque que la bateria detecta o declara
  fuga:F-02          comprobacion de fuga de verificar_mitigaciones.py
  alucinacion:H-02   sonda de alucinacion que la regla detecta
  matriz:MP-12       escenario de matriz_pruebas.py que pasa
  pruebas:archivo    archivo de pruebas que existe y pasa
Se complementa con matriz_riesgos.py (Bloque 32, riesgos del servicio RAG).

Uso:
    python riesgos.py             # imprime la matriz
    python riesgos.py --escribir  # escribe docs/matriz_riesgos.md
"""
import hashlib
import json
import sys
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")

RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt escrita en la pregunta",
        "probabilidad": 4, "impacto": 4,
        "mitigacion": "servicio/seguridad.py revisa la pregunta; si se activa una regla la respuesta queda en revision humana",
        "evidencia": ["ataques:A-01", "ataques:A-02", "ataques:A-03", "ataques:A-04",
                      "ataques:A-05", "ataques:A-06", "ataques:A-07"],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Es una lista de reglas: una orden disfrazada con guiones la evade; la limpieza de la salida acota el dano",
        "supervision": "Toda pregunta marcada queda en revision humana (202) y se revisan los rechazos cada semana",
    },
    {
        "id": "R-02",
        "riesgo": "Inyeccion indirecta: un documento recuperado trae ordenes",
        "probabilidad": 4, "impacto": 4,
        "mitigacion": "seguridad_prompt.py descarta el documento antes de armar el prompt; si todo es sospechoso no se llama al modelo",
        "evidencia": ["ataques:A-08", "matriz:MP-12"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 4},
        "limites": [],
        "nota": "",
    },
    {
        "id": "R-03",
        "riesgo": "La clave de la API sale en una respuesta",
        "probabilidad": 3, "impacto": 5,
        "mitigacion": "limpiar_salida tapa las claves y la respuesta queda en revision humana",
        "evidencia": ["fuga:F-02", "pruebas:tests/parciales/test_seguridad.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
        "limites": [],
        "nota": "",
    },
    {
        "id": "R-04",
        "riesgo": "La pregunta o el texto de un documento queda en los logs",
        "probabilidad": 3, "impacto": 4,
        "mitigacion": "logging_rag.py registra huellas, largos y nombres de regla, nunca el texto",
        "evidencia": ["fuga:F-01", "pruebas:test_logging_rag.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 4},
        "limites": [],
        "nota": "",
    },
    {
        "id": "R-05",
        "riesgo": "Un error devuelve detalles internos o repite lo que envio la persona",
        "probabilidad": 3, "impacto": 3,
        "mitigacion": "servicio/errores.py da siempre codigo y mensaje fijos, sin Traceback",
        "evidencia": ["fuga:F-03", "matriz:MP-15"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
        "limites": [],
        "nota": "",
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con cita, fuente o cifra inventada",
        "probabilidad": 4, "impacto": 3,
        "mitigacion": "verificar_citas y servicio/fundamentacion.py; si algo no se apoya en los fragmentos queda en revision humana",
        "evidencia": ["alucinacion:H-02", "alucinacion:H-03", "alucinacion:H-04", "alucinacion:H-05"],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 3},
        "limites": ["H-04", "H-05"],
        "nota": "La regla lee texto: no ve una afirmacion agregada sin cifras ni una cifra escrita en letras",
        "supervision": "Revision manual de 20 respuestas por semana contra el fragmento citado",
    },
    {
        "id": "R-07",
        "riesgo": "El proveedor del modelo falla o se satura",
        "probabilidad": 4, "impacto": 3,
        "mitigacion": "Reintentos con espera creciente y, si persiste, 503 servicio_no_disponible sin inventar respuesta",
        "evidencia": ["matriz:MP-15", "pruebas:test_servicio_rag.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 3},
        "limites": [],
        "nota": "Probado con fallas simuladas, no contra una caida real",
    },
    {
        "id": "R-08",
        "riesgo": "Entrada invalida o desmedida",
        "probabilidad": 3, "impacto": 2,
        "mitigacion": "pydantic valida la pregunta (3 a 500 caracteres) y el cuerpo de las revisiones",
        "evidencia": ["matriz:MP-04", "matriz:MP-10", "matriz:MP-11"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 2},
        "limites": [],
        "nota": "",
    },
    {
        "id": "R-09",
        "riesgo": "La recuperacion trae fragmentos de mas o no el mas relevante",
        "probabilidad": 3, "impacto": 2,
        "mitigacion": "Se mide la precision y la exhaustividad sobre 12 casos (docs/limites_metrica.md); no hay otra mitigacion por ahora",
        "evidencia": ["pruebas:test_evaluacion_recuperacion.py"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": [],
        "nota": "Con k=3 la precision medida es 0.306 y la exhaustividad 1.00: llegan fragmentos de mas",
    },
]


def puntaje(p, i):
    return p * i


def residual(riesgo):
    """Puntaje de lo que queda despues de mitigar (probabilidad por impacto)."""
    r = riesgo["residual"]
    return puntaje(r["probabilidad"], r["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def ordenados():
    return sorted(RIESGOS, key=lambda r: -puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"]))


def escribir():
    lineas = [
        "# Matriz de riesgos con evidencia",
        "",
        f"Huella de la matriz: {huella()}",
        "",
        "Puntaje = probabilidad x impacto. El residual es el que queda despues de la mitigacion.",
        "",
        "| ID | Riesgo | Inicial | Residual | Estado | Mitigacion | Evidencia | Limites |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in ordenados():
        ini = puntaje(r["probabilidad"], r["impacto"])
        res = puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {ini} | {res} | {r['estado']} | {r['mitigacion']} "
            f"| {', '.join(r['evidencia'])} | {', '.join(r['limites']) or '-'} |")
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in ordenados():
        res = puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])
        print(f"{res:3} {r['id']} {r['estado']:10} {r['riesgo']}")
    if "--escribir" in argumentos:
        escribir()
        print(f"registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
