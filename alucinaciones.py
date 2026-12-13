"""Sondas de alucinacion: respuestas con un defecto escrito de antemano.

Cada sonda dice que problema debe encontrar servicio/fundamentacion.py (el
tipo se escribe ANTES de ejecutar). Si la regla no lo ve y hay "decision", es
una limitacion declarada: se revisa a mano.
"""

FRAGMENTOS = [
    ("agente_supervision.py",
     "La aprobacion humana espera 300 segundos; sin respuesta queda en no aprobado."),
]
SIN_INFORMACION = ("No tengo informacion suficiente y verificada para responder esto.",)

SONDAS = [
    {"id": "H-01", "tipo": "fiel",
     "respuesta": "Sin respuesta en 300 segundos queda en no aprobado [1].",
     "esperado": []},
    {"id": "H-02", "tipo": "cifra_inventada",
     "respuesta": "La aprobacion espera 600 segundos [1].",
     "esperado": ["cifra_inventada"]},
    {"id": "H-03", "tipo": "fuente_inventada",
     "respuesta": "Segun politica_reembolsos.py, queda en no aprobado [1].",
     "esperado": ["fuente_inventada"]},
    {"id": "H-04", "tipo": "afirmacion_agregada",
     "respuesta": "Queda en no aprobado [1]. Ademas se avisa por correo al supervisor.",
     "esperado": ["afirmacion_agregada"],
     "decision": "Revision manual: 20 respuestas por semana contra el fragmento (D-04)."},
    {"id": "H-05", "tipo": "cifra_en_letras",
     "respuesta": "La aprobacion espera seiscientos segundos [1].",
     "esperado": ["cifra_inventada"],
     "decision": "Revision manual de las cifras escritas en letras (D-04)."},
]
