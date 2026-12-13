"""Datos de la prueba de transferencia: una persona que NO conoce el proyecto
lo pone en marcha leyendo solo README.md y docs/api.md.

Que se llena a mano, con lo que se vio de verdad (nunca se inventa):
  LECTOR         quien hizo la prueba (rol, no hace falta el nombre)
  PASADAS        una por intento: minutos, preguntas que hizo, tareas hechas
  OBSERVACIONES  cada tropiezo, con su causa y, si es del README o de la API,
                 el arreglo aplicado

Las 5 tareas: instalar el entorno, arrancar el servicio, comprobar /salud,
hacer una consulta, entender un error 422.
"""

TAREAS = ["instalar", "arrancar", "comprobar", "consultar", "error"]
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("readme", "api", "producto")

LECTOR = None  # ejemplo: "persona que no conocia el proyecto, sin experiencia en Python"

# ejemplo: {"minutos": 38, "preguntas": 2, "tareas": ["instalar", "arrancar"]}
PASADAS = []

# ejemplo: {"tarea": "arrancar", "que_paso": "...", "causa": "readme",
#           "arreglo": "se agrego el comando sin Docker al README"}
OBSERVACIONES = []
