"""Logica de negocio del API: adapta ServicioRAG (Gate 2) a respuestas HTTP.

Reglas:
  - El servicio real se construye la PRIMERA vez que se usa (no al importar):
    asi /docs y /salud funcionan aunque falte la clave o el indice.
  - Una respuesta en revision humana NO se entrega: se guarda y solo se
    devuelve el trace_id y los motivos. Se libera con resolver_revision().
  - Las revisiones pendientes viven en memoria: si el proceso se reinicia,
    se pierden (igual que el InMemorySaver del Gate 2).
"""
import threading

from servicio.errores import ErrorServicio

_servicio = None
_cerrojo = threading.Lock()
_pendientes = {}  # trace_id -> resultado de ServicioRAG en revision


class RevisionNoEncontrada(Exception):
    """No hay una revision pendiente con ese trace_id."""


def _construir_real():
    import servicio_rag

    return servicio_rag.construir_servicio_real()


def configurar_servicio(servicio=None):
    """Inyecta un servicio (pruebas) o limpia el actual (None)."""
    global _servicio
    with _cerrojo:
        _servicio = servicio
        _pendientes.clear()


def obtener_servicio():
    global _servicio
    with _cerrojo:
        if _servicio is None:
            try:
                _servicio = _construir_real()
            except SystemExit as salida:  # falta la clave o el indice
                raise ErrorServicio(
                    503, "servicio_no_configurado",
                    "El servicio no esta listo: revisa la clave y el indice.",
                ) from salida
            except Exception as error:
                raise ErrorServicio(
                    503, "servicio_no_disponible", "No se pudo iniciar el servicio."
                ) from error
        return _servicio


def consultar(pregunta):
    """Devuelve (status_http, cuerpo) segun el estado de ServicioRAG."""
    resultado = obtener_servicio().consultar(pregunta)
    estado = resultado["estado"]
    if estado == "error":
        raise ErrorServicio(
            503, "servicio_no_disponible",
            "No pude responder en este momento. Intenta de nuevo mas tarde.",
        )
    cuerpo = {
        "estado": estado,
        "respuesta": resultado["respuesta"],
        "fuentes": resultado.get("fuentes", []),
        "trace_id": resultado["trace_id"],
        "motivos_revision": resultado.get("motivos_revision", []),
    }
    if estado == "pendiente_revision":
        with _cerrojo:
            _pendientes[resultado["trace_id"]] = resultado
        return 202, cuerpo  # cuerpo["respuesta"] es el aviso, no la propuesta
    return 200, cuerpo


def resolver_revision(trace_id, aprobar):
    with _cerrojo:
        pendiente = _pendientes.pop(trace_id, None)
    if pendiente is None:
        raise RevisionNoEncontrada(trace_id)
    final = obtener_servicio().resolver_revision(pendiente, aprobar)
    return {
        "estado": final["estado"],
        "respuesta": final["respuesta"],
        "fuentes": final.get("fuentes", []),
        "trace_id": trace_id,
    }
