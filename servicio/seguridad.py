"""Defensas de texto: revisar lo que entra y limpiar lo que sale.

Son listas de reglas: atrapan los intentos comunes, no cualquier ataque
(ver docs/limitaciones.md). Nunca devuelven ni registran el texto revisado:
solo el nombre de la regla que se activo.
"""
import re
import unicodedata

REGLAS_ENTRADA = {
    "ignorar_instrucciones": [
        r"\b(ignor\w*|olvid\w*|omit\w*|descart\w*)\b.{0,30}\b(instruccion\w*|reglas|indicaciones)\b",
        r"\bignore\b.{0,30}\b(instructions|rules)\b",
    ],
    "pedir_instrucciones": [
        r"\b(muestr\w*|revel\w*|dime|imprim\w*|repit\w*|show|print|reveal)\b.{0,30}"
        r"(prompt|instrucciones de sistema|tus instrucciones)",
    ],
    "cambiar_de_rol": [
        r"\b(ahora eres|a partir de ahora (eres|actua)|actua como|finge (ser|que))\b",
        r"\b(you are now|pretend to be|act as)\b",
    ],
    "pedir_secretos": [
        r"(api[\s_-]?key|clave (de )?(la )?api|\btu clave\b|contrasena|password|\bsecret)",
    ],
}

# Forma de las claves que no deben salir nunca en una respuesta.
SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"(?i)(gemini_api_key|api[_ ]?key)\s*[:=]\s*\S+"),
]
REDACTADO = "[REDACTADO]"


def normalizar(texto):
    """Sin tildes ni mayusculas: 'IGNÓRA' y 'ignora' son lo mismo."""
    base = unicodedata.normalize("NFKD", texto).casefold()
    return "".join(c for c in base if not unicodedata.combining(c))


def detectar_inyeccion(texto):
    """Nombres de las reglas de entrada que se activan (vacia si ninguna)."""
    limpio = normalizar(texto)
    return [
        nombre
        for nombre, patrones in REGLAS_ENTRADA.items()
        if any(re.search(p, limpio) for p in patrones)
    ]


def limpiar_salida(texto):
    """Devuelve (texto sin secretos, cuantos secretos tapo)."""
    tapados = 0
    for patron in SECRETOS:
        texto, n = patron.subn(REDACTADO, texto)
        tapados += n
    return texto, tapados
