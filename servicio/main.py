"""API del servicio RAG. Se levanta desde la RAIZ del repositorio:

    uvicorn servicio.main:app --reload
    # documentacion interactiva: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, HTTPException, Response

from servicio import logica
from servicio.esquemas import (
    ConsultaEntrada,
    DecisionEntrada,
    RespuestaConsulta,
    RespuestaRevision,
)

app = FastAPI(
    title="Servicio RAG de michis",
    description="Responde preguntas sobre la documentacion del proyecto, "
    "siempre con fuente verificada y revision humana cuando hace falta.",
    version="0.1.0",
)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    """Vivo, sin tocar el modelo ni el indice."""
    return {"estado": "vivo"}


@app.post(
    "/consulta",
    response_model=RespuestaConsulta,
    tags=["consultas"],
    summary="Consultar la documentacion",
    responses={202: {"description": "Respuesta retenida: espera revision humana"}},
)
def consulta(entrada: ConsultaEntrada, response: Response):
    """Devuelve la respuesta con sus fuentes, o la deja en revision humana."""
    status, cuerpo = logica.consultar(entrada.pregunta)
    response.status_code = status
    return cuerpo


@app.post(
    "/revisiones/{trace_id}",
    response_model=RespuestaRevision,
    tags=["revisiones"],
    summary="Decidir una respuesta retenida",
)
def decidir_revision(trace_id: str, decision: DecisionEntrada):
    """La persona aprueba (True) o rechaza (False) una respuesta retenida."""
    try:
        return logica.resolver_revision(trace_id, decision.aprobar)
    except logica.RevisionNoEncontrada:
        raise HTTPException(status_code=404, detail="Revision no encontrada")
