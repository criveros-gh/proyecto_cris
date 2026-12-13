"""Muestra la respuesta del servicio a una peticion, sin red.

Uso:
    python mirar.py GET /salud
    python mirar.py POST /consulta '{"pregunta": "Hola?"}' [escenario]
El cuerpo es JSON; admite escapes como \\u0301. El escenario del servicio
simulado es normal por omision (ver servicio_simulado.py).
"""

import json
import sys

from fastapi.testclient import TestClient

from servicio_simulado import app_simulada


def main(argumentos):
    if len(argumentos) < 2:
        print(__doc__)
        return 2
    metodo, ruta = argumentos[0].upper(), argumentos[1]
    cuerpo = json.loads(argumentos[2]) if len(argumentos) > 2 else None
    escenario = argumentos[3] if len(argumentos) > 3 else "normal"
    cliente = TestClient(app_simulada, raise_server_exceptions=False)
    r = cliente.request(
        metodo, ruta, json=cuerpo, headers={"X-Escenario": escenario}
    )
    print(f"estado {r.status_code}")
    try:
        print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    except ValueError:
        print(r.text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
