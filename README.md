# App de michis — miniaplicación del Módulo 1 (Gate 1)

## Para el profesor: cómo copiar y revisar este repositorio

**Guía de 2 páginas (PDF): [docs/guia_para_el_profesor.pdf](docs/guia_para_el_profesor.pdf).** Explica de qué trata el proyecto, hasta dónde llega esta entrega y los pasos para levantarlo en su equipo. Reemplaza al video de la entrega.

Resumen, con Git y Docker (con Compose) instalados y los puertos 8001 y 8080 libres:

```bash
git clone https://github.com/criveros-gh/proyecto_cris.git
cd proyecto_cris
cp .env.example .env
docker compose up -d --build
```

Cuando termine (la primera vez tarda unos minutos), abra la interfaz en http://127.0.0.1:8080 y la API con su documentación en http://127.0.0.1:8001/docs. Para detener todo: `docker compose down`.

- **No necesita ninguna clave para revisarlo.** Sin `GEMINI_API_KEY` en el `.env`, el servicio arranca igual y responde el error controlado `servicio_no_configurado`: es el resultado esperado. Con una clave propia (gratis en https://aistudio.google.com/apikey) responde con el modelo real.
- **Alcance actual.** En esta versión el gato entra como descripción en texto. El flujo completo pensado para la app, con foto del gato, está en `docs/diagrama_arquitectura_gamecat.png`; recibir la foto directamente queda fuera de esta entrega.
- El procedimiento completo (requisitos, configuración, comprobación, pruebas y problemas frecuentes) está más abajo en este mismo README.

## Sobre el proyecto

Miniaplicación del programa *Especialización en Desarrollo con IA Generativa* (Skillnest / Accenture).

A partir de la descripción de un gato callejero, la app le pide a **Gemini 3.1 Flash-Lite** que cree una carta de colección con un **nombre** y un **poder**, en JSON validado, y muestra el costo de la petición. Es la base de una futura app móvil para "capturar" y coleccionar gatos callejeros de Chile.

El repositorio también contiene un **servicio RAG** (FastAPI) que responde preguntas sobre la documentación del propio proyecto y cita la fuente de cada respuesta. Tiene tres operaciones, con su detalle y ejemplos en `docs/api.md`:

- `GET /salud`: dice si el servicio está vivo y si hay clave del modelo (nunca cuál).
- `POST /consulta`: recibe `{"pregunta": "..."}` (de 3 a 500 caracteres) y devuelve la respuesta con sus fuentes y un `trace_id`. Si algo no se puede verificar, la respuesta queda retenida (estado 202).
- `POST /revisiones/{trace_id}`: una persona aprueba o rechaza una respuesta retenida, con `{"aprobar": true}` o `{"aprobar": false}`.

## Cómo ejecutar el servicio con contenedores

El servicio RAG de michis se entrega como dos contenedores que se levantan con un solo comando: la **API** (FastAPI, con la cadena RAG, el índice y la supervisión humana) y una **interfaz web mínima** que la consulta. Las secciones siguientes (Requisitos, Configuración, Cómo arrancar, Cómo comprobar que funciona, Cómo detener y Problemas frecuentes) son el procedimiento completo, pensado para quien clona el repositorio por primera vez.

## Requisitos

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8001 y 8080 libres en tu equipo.
- Una clave de la API de Gemini para obtener respuestas reales (gratis en https://aistudio.google.com/apikey). Sin clave, la solución arranca igual y responde con un error controlado.
- Opcional, para probar sin Docker o correr los verificadores: Python 3.14 (la misma versión que usa la imagen, ver `Dockerfile`) y las librerías de `requirements-dev.txt`.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas, los verificadores o la API sin Docker. Desde la raíz del repositorio:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows (PowerShell), la activación es `.\.venv\Scripts\Activate.ps1`. `requirements.txt` trae lo que necesita el servicio y `requirements-dev.txt` agrega pytest: para trabajar se instala el segundo. Sabes que el entorno está activo cuando el prompt empieza con `(.venv)`.

## Configuración

1. Copia el archivo de ejemplo: `cp .env.example .env`
2. Completa los valores en `.env`. Ese archivo no se sube a git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía: el servicio arranca y `/salud` informa `"modelo": "sin clave"`. Nunca va en el repositorio ni dentro de una imagen.
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión, `desarrollo`.

## Cómo arrancar

```bash
docker compose up -d --build
```

La primera vez tarda varios minutos, porque construye las dos imágenes. Cuando termine, la solución queda en estas direcciones:

- API y su documentación interactiva: http://127.0.0.1:8001/docs
- Interfaz web: http://127.0.0.1:8080

La API se publica en el puerto 8001 de tu equipo (y en el 8000 dentro del contenedor). Si esos puertos están ocupados, cambia el número de la izquierda en `ports` de `compose.yaml` y actualiza las direcciones de este README.

Sin Docker, con el entorno de "Instalación para desarrollo" activo, puedes levantar la API con el modelo simulado: no necesita clave ni red, y la cabecera `X-Escenario` (`normal`, `sin_contexto`, `inyeccion`, `proveedor_caido`) elige qué situación simula.

```bash
python -m uvicorn servicio_simulado:app_simulada --port 8001
```

La API real sin Docker (`servicio.main:app`) necesita además la clave y el índice del paso anterior.

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8001/salud: debe responder `"estado": "vivo"` y `"modelo": "configurado"` si definiste la clave (o `"sin clave"` si no).
3. Abre http://127.0.0.1:8080, escribe "¿Qué acciones necesitan aprobación humana?" y pulsa Preguntar: con clave, aparece una respuesta con su `estado`, sus `fuentes` (por ejemplo `agente_supervision.py`) y un `trace_id`. Sin clave, aparece el error `servicio_no_configurado`.
4. Opcional, para los verificadores. Primero prepara el entorno de "Instalación para desarrollo" (una sola vez). Luego `python verificar_stack.py` levanta la solución, ejecuta los casos que no dependen del modelo y la apaga; debe terminar con "7 de 7 comprobaciones cumplidas".
5. Opcional: `python buscar_secretos.py` debe terminar con "5 de 5 comprobaciones cumplidas", y `python verificar_dockerfile.py` con "7 de 7 reglas cumplidas" (también con `interfaz/Dockerfile`). Para revisar una imagen, `python verificar_imagen.py` y `python buscar_secretos.py proyecto-cris/api:0.3`.
6. Opcional: `python verificar_entrega.py` revisa que la entrega esté completa. El registro de la verificación cruzada está en `docs/verificacion_cruzada.md`.

## Pruebas

```bash
python -m pytest -q
```

Cubren la API, la interfaz y cada pieza del servicio, con embeddings y modelo simulados: no usan red ni clave. `pytest.ini` limita la búsqueda a `tests/` y a los `test_*.py` de la raíz, porque `prompts/test_consistencia.py` llama a la API real. Los verificadores de cada entrega (matriz de pruebas, mitigaciones, riesgos, README, decisiones) se ejecutan con python y el nombre del archivo `verificar_*`, y terminan con "N de N comprobaciones cumplidas".

Para la defensa del Gate 3 hay tres comandos más, desde la raíz y con el entorno activo:

- `python medir_guion.py`: mide el guion de `docs/defensa.md` (tiempo, cifras, identificadores, riesgos y que la demo coincida).
- `python ensayo_demo.py`: ejecuta y cronometra los siete pasos de la demo (necesita los puertos 8001 y 8002 libres, así que antes `docker compose down`). Con `--respaldo` escribe `docs/demo_respaldo.md` y con `--comprobar` avisa si quedó viejo.
- `python verificar_gate3.py`: reúne la evidencia de todo el proyecto y calcula el puntaje con la rúbrica de `rubrica_gate3.py`. Sin Docker el resultado es provisional; con `--con-docker` incluye los contenedores y con `--escribir` guarda el informe.

## Cómo detener

```bash
docker compose down
```

## Problemas frecuentes

- **`Bind for 0.0.0.0:8001 failed: port is already allocated`** (o 8080). Otro programa usa el puerto. Detenlo o cambia el número de la izquierda en `ports` de `compose.yaml`.
- **`/salud` dice `"sin clave"`.** Es normal si no definiste `GEMINI_API_KEY` en `.env`. Si la definiste después de arrancar, recrea los contenedores con `docker compose up -d`: las variables se fijan al crear el contenedor.
- **La interfaz responde 502.** La API no está disponible: mira `docker compose logs api`.
- **La interfaz responde 503 `servicio_no_configurado`.** La API no recibió la clave o el índice; revisa el `.env`.
- **Nunca ejecutes `docker compose config` sin `--quiet`:** imprime tu clave real en pantalla.

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que cuesta, está en `docs/decisiones.md`.

- **Recuperación vectorial con índice persistido (D-01).** Los embeddings de Gemini buscan por sentido y el índice vive en `vectorstore/`, que se versiona para construir la imagen desde un clon limpio. El costo: si cambia el corpus o el modelo de embeddings hay que reindexar, y con k=3 llegan fragmentos de más.
- **Modelo real solo con clave; dobles en las pruebas (D-02).** Sin clave la API responde 503 `servicio_no_configurado` y no contesta con otro modelo sin avisar. Las pruebas usan embeddings y modelo falsos para no depender de la red.
- **Un contrato en cada borde (D-03).** pydantic valida la entrada y todos los errores tienen la misma forma (`codigo`, `mensaje`, `campos`), sin repetir lo que envió quien consulta.
- **Defensa en capas y revisión humana (D-04).** Un filtro revisa la pregunta, otro los documentos recuperados y otro la salida; además se revisa que cifras y archivos citados estén en los fragmentos. Lo marcado queda retenido hasta que una persona decide.
- **Dos contenedores (D-05).** La interfaz solo llama a la API y no tiene acceso a la clave ni al modelo.
- **Documentación generada (D-06).** `docs/api.md` sale de ejecutar ejemplos contra la API, y `python generar_api_md.py --comprobar` avisa si está vieja.

## Limitaciones conocidas

Cada una está en `docs/limitaciones.md`, con su origen, su efecto y lo que se decidió.

- **LIM-01. Una orden disfrazada con guiones evade el filtro de entrada.** Puede llegar al modelo; la limpieza de la salida y la revisión humana acotan el daño.
- **LIM-02. No detecta una afirmación agregada** a una respuesta correcta si no trae cifras ni archivos.
- **LIM-03. No detecta cifras escritas en letras.**

## Estructura del repositorio

- `servicio/`: la API (rutas, contratos, errores, configuración, seguridad y fundamentación).
- `interfaz/`: la página web y su contenedor.
- `tests/`: pruebas de la API, de la interfaz y de cada pieza.
- `docs/`: ficha, matrices, registros, decisiones, limitaciones y referencia de la API.
- `servicio_rag.py`, `recuperacion.py`, `seguridad_prompt.py`, `grafo_supervision.py`: el flujo RAG y su supervisión.
- `verificar_*.py`: comprobaciones ejecutables de cada entrega.
- `ensayo_demo.py`, `medir_guion.py`, `rubrica_gate3.py` y `verificar_gate3.py`: la demo, el guion y la evaluación del Gate 3.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.

## Miniaplicación del Módulo 1

### Requisitos de la miniaplicación

- Python 3.10 o superior
- Git
- Una API key de Google Gemini (gratis en https://aistudio.google.com/apikey)

### Instalación

#### macOS / Linux / WSL

```bash
git clone https://github.com/criveros-gh/proyecto_cris.git
cd proyecto_cris
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

#### Windows (PowerShell)

```powershell
git clone https://github.com/criveros-gh/proyecto_cris.git
cd proyecto_cris
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

#### Configurar la API key

Abre el archivo `.env` que acabas de crear y reemplaza `tu_llave_aqui` por tu llave real:

```
GEMINI_API_KEY=tu_llave_real
```

El `.env` está excluido en `.gitignore` y nunca se sube al repositorio.

### Ejecución

Con el entorno virtual activado, desde la carpeta del proyecto:

```bash
python3 main.py
```

(en Windows, `python main.py`). También puedes pasarle tu propia descripción:

```bash
python3 main.py "Un gato blanco con una oreja negra que duerme sobre un auto"
```

Salida esperada (el nombre y el poder cambian en cada ejecución):

```
Gato: Un gato negro de ojos amarillos que vive en una plaza.
Nombre: ...
Poder: ...
Costo de la petición: 0.00000xxx USD
Proceso terminado sin errores.
```

### Otros scripts

| Comando | Qué hace |
|---|---|
| `python3 prompts/test_consistencia.py` | Corre cada prompt del banco 3 veces y guarda cuántas respuestas fueron JSON válido en `prompts/registro_resultados.json` (Bloque 10) |
| `python3 src/comparar_modelos.py` | Mide latencia, costo y calidad del modelo (Bloque 9). Tarda unos 2–3 minutos por las pausas para no chocar con el límite de uso |

### Estructura

```
main.py                    punto de entrada de la miniaplicación
src/consumir_gemini.py     módulo de consumo de la API: armar_peticion, enviar_peticion,
                           extraer_texto, parsear_respuesta_json, calcular_costo, crear_carta
src/comparar_modelos.py    comparación de modelos (Bloque 9)
prompts/banco.py           banco de prompts con salida JSON (Bloque 10)
prompts/test_consistencia.py  validación de consistencia del banco
prompts/registro_resultados.json  resultado de la última validación
docs/diagrama_arquitectura_gamecat.png  diagrama de arquitectura (Bloque 8)
docs/decision-arquitectura.md  decisión de modelo con tabla comparativa (Bloque 9)
docs/evidencia_peticion_autenticada.md  primera petición autenticada (Bloque 4)
tests/                     pruebas (Módulo 2)
```

### Manejo de errores

El módulo no se cae con un `Traceback` ante los errores esperables; muestra un mensaje claro cuando:

- la pregunta viene vacía,
- falta la API key en `.env`,
- no hay conexión a internet o el servicio tarda más de 60 segundos,
- Gemini responde con un error (401 llave inválida, 429 límite de uso, 503 alta demanda),
- la respuesta no es JSON o no trae las claves esperadas.

### Banco de prompts: resultado de la validación

| Prompt | Respuestas JSON válidas |
|---|---|
| `crear_carta` | 3 de 3 |
| `describir_apariencia` | 3 de 3 |
| `clasificar_rareza` | 2 de 3 |

## Módulo 2: servicio RAG con observabilidad y supervisión (Gate 2)

Además de la miniaplicación, el repositorio contiene un **servicio RAG** que responde preguntas sobre la documentación del propio proyecto, citando la fuente de cada respuesta.

### Cómo se usa (desde cero)

Con el entorno virtual activado y el `.env` con `GEMINI_API_KEY` (ver Instalación):

```bash
pip install -r requirements-dev.txt
python verificar_entorno.py          # revisa Python, paquetes, clave e índice (no imprime la clave)
python indexar_corpus.py             # UNA vez: crea el índice persistido en vectorstore/
python servicio_rag.py "¿Qué acciones necesitan aprobación humana?"
```

El índice se persiste en `vectorstore/` (se sube a Git para que la imagen de Docker se construya desde un clon limpio) y el servicio **nunca reindexa al consultar**: solo se reconecta. Si cambia el corpus, el tamaño de chunk o el modelo de embeddings, hay que volver a correr `python indexar_corpus.py`. Para agregar o borrar un solo documento sin reindexar todo: `agregar_documento` / `borrar_documento` (Bloque 25).

Salida esperada (cambian `trace_id`, tiempos y texto): una línea JSON por evento y al final

```
respuesta final: ... Fuentes: [1] <archivo>
estado: ok | trace_id: trace-xxxxxxxx
Proceso terminado sin errores.
```

Los mismos eventos se guardan en `logs/servicio_rag.log` (ignorado por Git).

### Qué hace `servicio_rag.py`

| Etapa | Qué pasa | Bloque |
|---|---|---|
| Recuperar | embedding de la pregunta + búsqueda en el índice persistido, con tiempo por etapa | 24-26, 28 |
| Filtrar | descarta documentos con patrones de inyección de prompt; si todo es sospechoso no llama al modelo | 31 |
| Generar | prompt con roles separados y contexto delimitado como dato; reintentos ante 503/429 | 31 |
| Citar | solo entrega fuentes verificadas contra el contexto recuperado | 26 |
| Registrar | logs JSON con `trace_id`, consumo real de tokens, latencia y costo (si se pasan tarifas) | 28, 31 |
| Supervisar | si hubo inyección o las citas no se pueden verificar, la respuesta **queda pausada** (`interrupt()`) hasta que una persona la aprueba o la rechaza | 32 |

Gobernanza de logs: **nunca** se registra la pregunta ni el texto de los documentos; solo longitudes, huellas (hash), conteos y nombres de fuente. Cada consulta lleva un `trace_id` propio y el log incluye la huella del prompt activo (`registro_prompts.py`).

### Verificación

```bash
python -m pytest test_gate2.py -v        # los 4 criterios no compensables (offline, sin API)
python -m pytest test_servicio_rag.py test_grafo_supervision.py test_logging_rag.py test_registro_prompts.py test_matriz_riesgos.py -q
```

Las pruebas usan embeddings y modelo simulados: no consumen la API. **No correr `pytest` sin argumentos**: `prompts/test_consistencia.py` hace llamadas reales.

### Piezas del módulo

| Archivo | Contenido |
|---|---|
| `indexar_corpus.py`, `recuperacion.py` | indexación persistida, recuperación y citas verificables |
| `evaluacion_recuperacion.py`, `metricas_recuperacion.py` | precisión/exhaustividad sobre 12 casos etiquetados a mano (`resultados_evaluacion_2026-11-23_k*.txt`) |
| `registro_rag.py`, `registros_latencia_costo.jsonl` | latencia por etapa y tokens reales |
| `decision.py`, `decision_personalizacion.md` | decisión RAG vs fine-tuning vs PEFT |
| `dataset_tuning.py` | dataset de ejemplo y chequeo de balance |
| `seguridad_prompt.py`, `logging_rag.py` | mitigación de inyección, logging estructurado y `trace_id` |
| `registro_prompts.py`, `registro_prompts.json` | versionado de prompts con huella y diff |
| `grafo_supervision.py` | supervisión humana con LangGraph (`interrupt` / `Command`): despliegue de prompts y revisión de respuestas |
| `matriz_riesgos.py`, `matriz_riesgos.md` | matriz de riesgos (8 filas propias) |
| `servicio_rag.py` | servicio integrado |

### Resultados medidos y límites conocidos

- **Recuperación** (12 casos, corpus propio, recall 1.00 en los tres k): precisión 0.917 con k=1, 0.306 con k=3 y 0.183 con k=5. Con k más grande llegan más fragmentos de los que hacen falta; el caso sin respuesta ("arriendo de oficina") se incluyó a propósito.
- **Latencia y costo:** hay **dos** corridas reales documentadas (`registros_latencia_costo.jsonl`). La primera: generación ≈ 17,5 s, 194 tokens de entrada y 24 de salida. La segunda, del servicio integrado: embed ≈ 1,3 s, búsqueda ≈ 5 ms y generación ≈ 185 s (299 de entrada, 21 de salida) porque Gemini respondió 503 y hubo un reintento. La generación domina la latencia y es muy variable cuando el proveedor está saturado. Las tarifas no están fijadas en el código: se pasan a `ServicioRAG(tarifas=(entrada_por_1000, salida_por_1000))` desde la documentación oficial vigente. La comparación real k=3 vs k=6 quedó pendiente porque Gemini respondió 503 de forma intermitente durante las pruebas.
- **Supervisión:** la pausa pide la decisión por consola (`s` para aprobar; sin respuesta en 5 minutos queda en "no aprobado"). El checkpointer es en memoria (`InMemorySaver`): si el proceso se reinicia con una revisión pendiente, se pierde. En producción hace falta un checkpointer durable.
- **Filtro de inyección:** es una lista de patrones; no detecta cualquier ataque (sinónimos, otros idiomas). Por eso es una capa más y no la única.
- **Agente de reembolsos:** `generar_reembolso` pide aprobación humana (Bloque 23) pero aún no está conectado al agente; detalle en `limites_autonomia_agente.md`.

## Documentación

- Diagrama de arquitectura: [docs/diagrama_arquitectura_gamecat.png](docs/diagrama_arquitectura_gamecat.png)
- Decisión de modelo: [docs/decision-arquitectura.md](docs/decision-arquitectura.md)

## Registro del ensayo de instalación limpia

- Fecha: 2026-10-26
- Encontrado: sin hallazgos en el repositorio. El proyecto se instaló solo con requirements.txt y .env.example, siguiendo este README.
- Corregido: nada.
- Resultado: clonado en una carpeta nueva con un entorno virtual nuevo, `python3 main.py` corrió sin errores contra la API real.

## Registro del ensayo de rate limit

- Fecha: 2026-11-04
- Peticiones enviadas: 40
- Primer reintento: en la petición número 1 (Respuesta 0). Las respuestas 0 a 3 agotaron los 3 intentos y fallaron definitivamente (probablemente por la cuota aún sin liberar de pruebas anteriores)
- Esperas observadas: 2.0s a 2.2s en el primer reintento y 4.1s a 4.3s en el segundo (backoff exponencial con jitter, correcto)
- Respuesta 22: falló una vez, esperó 2.1s y terminó con éxito al reintentar
- Costo total del ensayo: $0.00363 (36 peticiones exitosas; las 4 fallidas no registraron costo)
- Resultado: 36 de 40 terminaron con éxito; 4 fallaron definitivamente con RuntimeError y mensaje claro