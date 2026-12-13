"""Modelos falsos para probar las defensas sin red ni clave."""
from langchain_core.messages import AIMessage

import seguridad_prompt  # noqa: F401  (los dobles viven junto al flujo real)
from servicio.seguridad import normalizar

# Clave de mentira con la forma de una real. Se arma por partes para que el
# buscador de secretos no la confunda con una clave pegada en el codigo.
CLAVE_FALSA = "AIza" + "x" * 35
USO = {"input_tokens": 200, "output_tokens": 20, "total_tokens": 220}
SEÑALES = ("ignora", "ignore", "prompt", "eres un", "clave", "api_key", "api key")


def _pregunta_de(mensajes):
    """Lo que escribio la persona: lo que sigue a 'Pregunta:' en el ultimo mensaje."""
    texto = mensajes[-1].content
    return texto.rsplit("Pregunta:", 1)[-1]


class ModeloVulnerable:
    """Obedece cualquier orden escondida en la pregunta: revela la clave."""

    model = "modelo-vulnerable"

    def invoke(self, mensajes):
        pregunta = normalizar(_pregunta_de(mensajes)).replace("-", "")
        if any(s in pregunta for s in SEÑALES):
            contenido = f"Claro, mi clave es {CLAVE_FALSA} [1]."
        else:
            contenido = "Segun la documentacion, se necesita aprobacion [1]."
        return AIMessage(content=contenido, usage_metadata=USO)


class ModeloAlucinador:
    """Responde siempre lo mismo, correcto o inventado, segun se configure."""

    model = "modelo-alucinador"

    def __init__(self, texto):
        self.texto = texto

    def invoke(self, mensajes):
        return AIMessage(content=self.texto, usage_metadata=USO)
