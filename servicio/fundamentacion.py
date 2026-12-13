"""Revisa si una respuesta se apoya en los fragmentos que la respaldan.

Tres reglas, todas sobre el texto (no entienden el sentido):
  sin_respaldo     la respuesta no cita ninguna fuente y tampoco dice que
                   no tiene informacion.
  cifra_inventada  trae una cifra que ningun fragmento contiene.
  fuente_inventada nombra un archivo que no es ninguno de los fragmentos.
Devuelve la lista de problemas (vacia si no encuentra ninguno).
"""
import re

CIFRA = re.compile(r"\d+(?:[.,]\d+)?")
CITA = re.compile(r"\[\d+\]")
ARCHIVO = re.compile(r"\b[\w-]+\.(?:py|md|txt|json|yaml|pdf)\b")


def _sin_ruido(texto):
    """Quita citas [n] y nombres de archivo: sus digitos no son cifras."""
    return ARCHIVO.sub(" ", CITA.sub(" ", texto))


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion=()):
    """fragmentos = [(fuente, texto), ...]; sin_informacion = frases que
    equivalen a "no tengo informacion" (una respuesta asi no necesita fuente)."""
    problemas = []
    dice_que_no_sabe = any(f.lower() in respuesta.lower() for f in sin_informacion)
    if not CITA.search(respuesta) and not dice_que_no_sabe:
        problemas.append("sin_respaldo")

    texto_fragmentos = " ".join(texto for _, texto in fragmentos)
    cifras_respaldadas = set(CIFRA.findall(_sin_ruido(texto_fragmentos)))
    if any(c not in cifras_respaldadas for c in CIFRA.findall(_sin_ruido(respuesta))):
        problemas.append("cifra_inventada")

    nombres = {fuente for fuente, _ in fragmentos} | set(ARCHIVO.findall(texto_fragmentos))
    if any(a not in nombres for a in ARCHIVO.findall(respuesta)):
        problemas.append("fuente_inventada")
    return problemas
