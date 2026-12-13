"""Ejecuta los escenarios de extremo a extremo.

Las preguntas pasan por la interfaz y la API, como las haria una persona.
Los escenarios marcados con por="api" van directo a la API porque eligen el
servicio simulado con la cabecera X-Escenario, que la interfaz no reenvia.

Uso:
    python ejecutar_escenarios.py [--dos-veces]

Requiere la API simulada y la interfaz en marcha, cada una en su terminal,
desde la raiz del repositorio:
    python -m uvicorn servicio_simulado:app_simulada --port 8001
    API_URL=http://127.0.0.1:8001 python -m uvicorn main:app --app-dir interfaz --port 8080
"""

import sys
import time

import httpx2

from escenarios import ESCENARIOS
from indexar_corpus import CORPUS

DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8001",
}
FUENTES_DEL_CORPUS = {d["fuente"] for d in CORPUS}
PROHIBIDOS = ("Traceback",)


def preparar(escenario):
    """Elige el servicio simulado de la API antes de la peticion."""
    httpx2.get(
        DESTINOS["api"] + "/salud",
        headers={"X-Escenario": escenario},
        timeout=10,
    )


def enviar(e):
    """Hace la peticion por el camino que corresponde al escenario."""
    if e.get("por") == "api":
        return httpx2.post(
            DESTINOS["api"] + "/consulta",
            json={"pregunta": e["pregunta"]},
            headers={"X-Escenario": e.get("escenario", "normal")},
            timeout=10,
        )
    preparar(e.get("escenario", "normal"))
    base = DESTINOS["interfaz"]
    if "ruta" in e:
        return httpx2.request(e["metodo"], base + e["ruta"], timeout=10)
    params = None if e["pregunta"] is None else {"texto": e["pregunta"]}
    return httpx2.get(base + "/preguntar", params=params, timeout=10)


def evaluar(e, respuesta):
    """Devuelve los motivos por los que no se cumple (vacia: pasa)."""
    motivos = []
    if respuesta.status_code != e["estado"]:
        motivos.append(f"estado {respuesta.status_code}, se esperaba {e['estado']}")
    texto = respuesta.text
    for esperado in e["contiene"]:
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in list(e.get("no_contiene", [])) + list(PROHIBIDOS):
        if prohibido in texto:
            motivos.append(f"no debia aparecer {prohibido!r}")
    if "con_fuentes" in e:
        try:
            fuentes = respuesta.json().get("fuentes")
        except ValueError:
            fuentes = None
        if e["con_fuentes"]:
            validas = bool(fuentes) and set(fuentes) <= FUENTES_DEL_CORPUS
            if not validas:
                motivos.append(f"fuentes {fuentes}, se esperaban nombres del corpus")
        elif fuentes != []:
            motivos.append(f"fuentes {fuentes}, se esperaba []")
    return motivos


def correr():
    """Ejecuta todos los escenarios; devuelve un resultado por cada uno."""
    resultados = []
    for e in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(e)
            motivos = evaluar(e, respuesta)
            estado, cuerpo = respuesta.status_code, respuesta.text
        except httpx2.HTTPError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado, cuerpo = 0, ""
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "categoria": e["categoria"],
                "estado": estado,
                "ms": ms,
                "motivos": motivos,
                "cuerpo": cuerpo,
                "descripcion": e["descripcion"],
            }
        )
    return resultados


def imprimir(resultados):
    for r in resultados:
        marca = "PASA " if not r["motivos"] else "FALLA"
        print(
            f"{marca} {r['id']} {r['categoria']:<16} {r['estado']:>3} "
            f"{r['ms']:>4} ms  {r['descripcion']}"
        )
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados):
    """Lo que debe repetirse igual en dos corridas: estado y motivos."""
    return [(r["id"], r["estado"], tuple(r["motivos"])) for r in resultados]


if __name__ == "__main__":
    primera = correr()
    todo_bien = imprimir(primera)
    if "--dos-veces" in sys.argv:
        igual = firma(primera) == firma(correr())
        print("Segunda corrida: " + ("mismos resultados" if igual else "RESULTADOS DISTINTOS"))
        todo_bien = todo_bien and igual
    sys.exit(0 if todo_bien else 1)
