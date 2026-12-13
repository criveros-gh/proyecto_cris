"""API del servicio RAG. Se levanta desde la RAIZ del repositorio:

    uvicorn servicio.main:app --reload
    # documentacion interactiva: http://127.0.0.1:8000/docs
"""
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Response

from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import (
    ConsultaEntrada,
    DecisionEntrada,
    ErrorRespuesta,
    RespuestaConsulta,
    RespuestaRevision,
)

app = FastAPI(
    title="Servicio RAG de michis",
    description="Responde preguntas sobre la documentacion del proyecto, "
    "siempre con fuente verificada y revision humana cuando hace falta.",
    version="0.2.0",
)
registrar(app)

ERRORES = {
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
    503: {"model": ErrorRespuesta, "description": "Servicio no disponible."},
}


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    """Vivo, sin tocar el modelo ni el indice. Dice si hay clave, nunca cual."""
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    return {
        "estado": "vivo",
        "entorno": config.entorno(),
        "modelo": modelo,
    }


@app.post(
    "/consulta",
    response_model=RespuestaConsulta,
    tags=["consultas"],
    summary="Consultar la documentacion",
    responses={
        **ERRORES,
        202: {"description": "Respuesta retenida: espera revision humana"},
    },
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
    responses={
        **ERRORES,
        404: {"model": ErrorRespuesta, "description": "Revision no encontrada."},
    },
)
def decidir_revision(
    trace_id: Annotated[
        str,
        Path(
            min_length=1,
            max_length=64,
            description="Identificador de la traza retenida.",
        ),
    ],
    decision: DecisionEntrada,
):
    """La persona aprueba (True) o rechaza (False) una respuesta retenida."""
    try:
        return logica.resolver_revision(trace_id, decision.aprobar)
    except logica.RevisionNoEncontrada:
        raise HTTPException(404, f"No hay una revision pendiente con el trace_id {trace_id}.")
