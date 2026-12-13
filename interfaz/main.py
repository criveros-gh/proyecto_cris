import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}
API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz del servicio RAG de michis")


@app.exception_handler(RequestValidationError)
async def entrada_invalida(request, exc):
    """Mismo formato de error que la API: codigo, mensaje y campos."""
    campos = [
        {
            "campo": ".".join(str(p) for p in e["loc"][1:]) or "peticion",
            "problema": e["msg"],
        }
        for e in exc.errors()
    ]
    return JSONResponse(
        {
            "codigo": "entrada_invalida",
            "mensaje": "La peticion no cumple el formato esperado.",
            "campos": campos,
        },
        status_code=422,
    )

@app.exception_handler(StarletteHTTPException)
async def error_http(request, exc):
    """Ruta inexistente o metodo no permitido, con el formato de la API."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return JSONResponse(
        {"codigo": codigo, "mensaje": str(exc.detail)},
        status_code=exc.status_code,
    )


PAGINA = """<!doctype html>
<meta charset="utf-8">
<title>Servicio RAG de michis</title>
<h1>Servicio RAG de michis</h1>
<input id="q" size="40" placeholder="Escribe tu pregunta">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<script>
async function preguntar() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  document.getElementById("r").textContent =
    JSON.stringify(await r.json(), null, 2);
}
</script>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    datos = json.dumps({"pregunta": texto}).encode()
    peticion = urllib.request.Request(
        API_URL + "/consulta",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=60) as r:
            return JSONResponse(json.loads(r.read()), status_code=r.status)
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read()), status_code=e.code)
    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
