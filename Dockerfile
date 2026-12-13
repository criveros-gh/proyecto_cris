FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd --create-home --uid 10001 app

# El servicio real (servicio_rag) necesita estos modulos y el indice vectorial
COPY --chown=app:app servicio/ servicio/
COPY --chown=app:app servicio_rag.py agente_supervision.py cadena_tres_pasos.py grafo_supervision.py indexar_corpus.py logging_rag.py recuperacion.py registro_prompts.py registro_rag.py seguridad_prompt.py ./
COPY --chown=app:app vectorstore/ vectorstore/

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
