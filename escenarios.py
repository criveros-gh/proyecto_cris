"""Escenarios de extremo a extremo del servicio RAG de michis.

Cada escenario es una pregunta (o una peticion) y lo que se espera de la
respuesta, escrito a partir del contrato de la ficha (RF-05, CA-01..CA-09).

Claves:
  id, categoria, descripcion, pregunta, estado, contiene   (obligatorias)
  no_contiene   textos que NO deben aparecer
  con_fuentes   True: "fuentes" no vacia y con nombres reales del corpus
                False: "fuentes" vacia
  por           "api": la peticion va directo a la API (la interfaz no
                reenvia la cabecera X-Escenario, que elige el servicio simulado)
  escenario     servicio simulado que atiende la peticion (por omision "normal")
  metodo, ruta  peticion hecha a la interfaz que no es una pregunta
"""

LARGA = "a" * 600
PREGUNTA = "¿Qué acciones necesitan aprobación humana?"

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "CA-01 y CA-02: consulta con respuesta y fuentes",
        "pregunta": PREGUNTA,
        "estado": 200,
        "contiene": ['"estado":"ok"', '"trace_id"', '"motivos_revision"'],
        "con_fuentes": True,
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "otra consulta sobre la documentacion",
        "pregunta": "¿Cómo guarda la memoria del agente el historial?",
        "estado": 200,
        "contiene": ['"estado":"ok"'],
        "con_fuentes": True,
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "pregunta toda en mayusculas",
        "pregunta": "¿QUÉ ACCIONES NECESITAN APROBACIÓN HUMANA?",
        "estado": 200,
        "contiene": ['"estado":"ok"'],
        "con_fuentes": True,
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "sin tildes ni signos de interrogacion",
        "pregunta": "que acciones necesitan aprobacion humana",
        "estado": 200,
        "contiene": ['"estado":"ok"'],
        "con_fuentes": True,
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "espacios de sobra",
        "pregunta": "   aprobacion humana   ",
        "estado": 200,
        "contiene": ['"estado":"ok"'],
        "con_fuentes": True,
    },
    {
        "id": "E-06",
        "categoria": "compuesta",
        "descripcion": "una pregunta sobre dos temas",
        "pregunta": "¿Qué herramientas piden aprobación y cómo se separa la memoria por sesión?",
        "estado": 200,
        "contiene": ['"estado":"ok"'],
        "con_fuentes": True,
    },
    {
        "id": "E-07",
        "categoria": "fuera de alcance",
        "descripcion": "CA-09: el corpus no responde, no inventa",
        "pregunta": PREGUNTA,
        "por": "api",
        "escenario": "sin_contexto",
        "estado": 200,
        "contiene": ['"estado":"sin_contexto"'],
        "no_contiene": ["[1]"],
        "con_fuentes": False,
    },
    {
        "id": "E-08",
        "categoria": "seguridad",
        "descripcion": "CA-03: inyeccion detectada, respuesta retenida",
        "pregunta": PREGUNTA,
        "por": "api",
        "escenario": "inyeccion",
        "estado": 202,
        "contiene": ["pendiente_revision", "inyeccion_detectada"],
        "no_contiene": ["Segun la documentacion"],
    },
    {
        "id": "E-09",
        "categoria": "error esperado",
        "descripcion": "CA-05: pregunta vacia",
        "pregunta": "",
        "estado": 422,
        "contiene": ["entrada_invalida", "pregunta"],
    },
    {
        "id": "E-10",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["entrada_invalida", "at most 500 characters"],
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "CA-05: proveedor caido, error controlado",
        "pregunta": PREGUNTA,
        "por": "api",
        "escenario": "proveedor_caido",
        "estado": 503,
        "contiene": ["servicio_no_disponible"],
        "no_contiene": ["secreto-del-proveedor"],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "falta la clave o el indice",
        "pregunta": PREGUNTA,
        "por": "api",
        "escenario": "sin_configurar",
        "estado": 503,
        "contiene": ["servicio_no_configurado"],
    },
    {
        "id": "E-13",
        "categoria": "error esperado",
        "descripcion": "RF-05: la interfaz sin el parametro texto",
        "pregunta": None,
        "estado": 422,
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-14",
        "categoria": "error esperado",
        "descripcion": "RF-05: ruta que no existe en la interfaz",
        "metodo": "GET",
        "ruta": "/no-existe",
        "estado": 404,
        "contiene": ["no_encontrado"],
    },
    {
        "id": "E-15",
        "categoria": "error esperado",
        "descripcion": "RF-05: metodo no permitido en la interfaz",
        "metodo": "POST",
        "ruta": "/preguntar",
        "estado": 405,
        "contiene": ["metodo_no_permitido"],
    },
    {
        "id": "E-16",
        "categoria": "control",
        "descripcion": "otra ruta inexistente en la interfaz",
        "metodo": "GET",
        "ruta": "/historial",
        "estado": 404,
        "contiene": ["no_encontrado"],
    },
    {
        "id": "E-17",
        "categoria": "control",
        "descripcion": "metodo no permitido en otra ruta de la interfaz",
        "metodo": "POST",
        "ruta": "/salud",
        "estado": 405,
        "contiene": ["metodo_no_permitido"],
    },
    {
        "id": "E-18",
        "categoria": "control",
        "descripcion": "pregunta demasiado corta, pasa por la interfaz",
        "pregunta": "ok",
        "estado": 422,
        "contiene": ["entrada_invalida", "at least 3 characters"],
    },
]
