"""Genera docs/api.md ejecutando los ejemplos contra la API.

Uso:
    python generar_api_md.py              escribe docs/api.md
    python generar_api_md.py --comprobar  avisa si docs/api.md esta vieja
Las respuestas salen de ejecutar cada ejemplo con el servicio simulado
(sin red ni clave). El trace_id, que es aleatorio, se reemplaza por uno fijo
para que el archivo no cambie entre ejecuciones.
"""

import json
import os
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

import servicio_simulado
from ejemplos_api import EJEMPLOS
from servicio import logica
from servicio.main import app

DESTINO = Path("docs/api.md")
TRACE_FIJO = "trace-1a2b3c4d"
CLAVE_FALSA = "AIza" + "x" * 35
TRACE = re.compile(r"trace-[0-9a-f]{8}")


def sin_ejemplos(spec):
    """Problemas de documentacion que el OpenAPI debe no tener."""
    problemas = []
    for ruta, ops in spec["paths"].items():
        for metodo, op in ops.items():
            nombre = f"{metodo.upper()} {ruta}"
            if not op.get("summary"):
                problemas.append(f"{nombre} sin summary")
            if not op.get("description"):
                problemas.append(f"{nombre} sin description")
            for codigo, r in op.get("responses", {}).items():
                if not r.get("description") or r["description"] == "Successful Response" and codigo != "200":
                    problemas.append(f"{nombre} {codigo} sin descripcion propia")
    for nombre, esquema in spec["components"]["schemas"].items():
        if nombre in ("HTTPValidationError", "ValidationError"):
            continue
        for campo, datos in esquema.get("properties", {}).items():
            if not datos.get("description"):
                problemas.append(f"{nombre}.{campo} sin descripcion")
    if "ErrorRespuesta" not in spec["components"]["schemas"]:
        problemas.append("falta el esquema ErrorRespuesta")
    return problemas


def ejecutar(ejemplo, trazas):
    """Ejecuta un ejemplo; devuelve (peticion, estado, cuerpo)."""
    previo = os.environ.get("GEMINI_API_KEY")
    if "clave" in ejemplo:
        if ejemplo["clave"]:
            os.environ["GEMINI_API_KEY"] = CLAVE_FALSA
        else:
            os.environ.pop("GEMINI_API_KEY", None)
    ruta = ejemplo["ruta"]
    if "trace_de" in ejemplo:
        # repite la consulta que dejo la respuesta retenida y usa su trace_id
        origen = next(e for e in EJEMPLOS if e["id"] == ejemplo["trace_de"])
        logica.configurar_servicio(servicio_simulado.construir_escenario(origen["escenario"]))
        cliente = TestClient(app)
        r = cliente.post(origen["ruta"], json=origen["json"])
        ruta = ruta.replace("{trace_id}", r.json()["trace_id"])
    elif "escenario" in ejemplo:
        logica.configurar_servicio(servicio_simulado.construir_escenario(ejemplo["escenario"]))
    try:
        cliente = TestClient(app)
        r = cliente.request(ejemplo["metodo"], ruta, json=ejemplo.get("json"))
    finally:
        logica.configurar_servicio(None)
        if previo is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = previo
    cuerpo = json.loads(TRACE.sub(TRACE_FIJO, json.dumps(r.json(), ensure_ascii=False)))
    return TRACE.sub(TRACE_FIJO, ruta), r.status_code, cuerpo


def curl_de(ejemplo, ruta):
    partes = [f"curl -s -X {ejemplo['metodo']} http://127.0.0.1:8001{ruta}"]
    if "json" in ejemplo:
        partes.append("-H 'Content-Type: application/json'")
        partes.append("-d '" + json.dumps(ejemplo["json"], ensure_ascii=False) + "'")
    return " \\\n  ".join(partes)


def python_de(ejemplo, ruta):
    lineas = ["import httpx2", ""]
    args = f'"http://127.0.0.1:8001{ruta}"'
    if "json" in ejemplo:
        args += f", json={ejemplo['json']!r}"
    lineas.append(f"r = httpx2.{ejemplo['metodo'].lower()}({args})")
    lineas.append("print(r.status_code, r.json())")
    return "\n".join(lineas)


def construir():
    spec = app.openapi()
    problemas = sin_ejemplos(spec)
    if problemas:
        raise SystemExit("OpenAPI incompleto: " + "; ".join(problemas))
    salida = [
        "# Referencia de la API",
        "",
        "Generado por `python generar_api_md.py`; no se edita a mano. "
        "Cada respuesta sale de ejecutar el ejemplo contra la API con el "
        "servicio simulado. Con Docker la API escucha en `http://127.0.0.1:8001`.",
        "",
        "Los errores tienen siempre la misma forma: `codigo`, `mensaje` y, "
        "si aplica, `campos`. El `trace_id` de los ejemplos es ficticio.",
        "",
        "## Operaciones",
        "",
    ]
    for ruta, ops in spec["paths"].items():
        for metodo, op in ops.items():
            salida.append(f"- `{metodo.upper()} {ruta}`: {op['summary']}. {op['description']}")
    salida.append("")
    salida.append("## Ejemplos")
    for e in EJEMPLOS:
        ruta, estado, cuerpo = ejecutar(e, {})
        salida += [
            "", f"### {e['titulo']}", "",
            "```bash", curl_de(e, ruta), "```", "",
            "```python", python_de(e, ruta), "```", "",
            f"Respuesta, estado {estado}:", "",
            "```json", json.dumps(cuerpo, ensure_ascii=False, indent=2), "```",
        ]
    return "\n".join(salida) + "\n"


def main(argumentos):
    texto = construir()
    if "--comprobar" in argumentos:
        actual = DESTINO.read_text(encoding="utf-8") if DESTINO.exists() else ""
        if actual != texto:
            print("docs/api.md esta vieja: ejecuta python generar_api_md.py")
            return 1
        print("docs/api.md esta al dia")
        return 0
    DESTINO.write_text(texto, encoding="utf-8")
    print(f"escrito {DESTINO} con {len(EJEMPLOS)} ejemplos")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
