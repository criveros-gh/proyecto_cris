"""Contrato del API: lo que entra y lo que sale (modelos de Pydantic)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ConsultaEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta sobre la documentacion, entre 3 y 500 caracteres.",
        examples=["¿Qué acciones necesitan aprobación humana?"],
    )


class DecisionEntrada(BaseModel):
    aprobar: bool = Field(
        description="True entrega la respuesta retenida; False la descarta."
    )


class RespuestaConsulta(BaseModel):
    """Respuesta de /consulta. Si queda en revision NO trae el texto propuesto."""

    estado: Literal["ok", "sin_contexto", "pendiente_revision"] = Field(
        description="Resultado de la consulta."
    )
    respuesta: str = Field(description="Texto de la respuesta o aviso de revision.")
    fuentes: list[str] = Field(
        default_factory=list,
        description="Documentos que la respaldan; vacia si no hay.",
    )
    trace_id: str = Field(description="Identificador de la traza de la consulta.")
    motivos_revision: list[str] = Field(
        default_factory=list,
        description="Motivos por los que quedo en revision humana.",
    )


class RespuestaRevision(BaseModel):
    estado: Literal["entregada", "retenida"] = Field(
        description="Decision tomada sobre la respuesta retenida."
    )
    respuesta: str = Field(description="Texto entregado o aviso de retencion.")
    fuentes: list[str] = Field(
        default_factory=list,
        description="Documentos que la respaldan; vacia si se retuvo.",
    )
    trace_id: str = Field(description="Identificador de la traza revisada.")


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Que regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Codigo estable del error.")
    mensaje: str = Field(description="Explicacion legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )
