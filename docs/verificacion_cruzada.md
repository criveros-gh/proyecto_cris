# Verificación cruzada del despliegue
Revisor: Cristopher Riveros (autorrevisión)
Repositorio revisado: proyecto_cris (rama main)
Fecha: 2026-12-13
Se siguió únicamente: README.md

Nota: es una autorrevisión hecha el mismo día de la entrega, en un clon limpio (`git clone` en una carpeta nueva del Escritorio, con una clave de Gemini nueva en su `.env`). No cumple la espera de un día que sugiere la clase para este caso y no reemplaza la mirada de otra persona. Una sola ayuda quedó fuera del README: se intentó abrirlo con el comando `code`, que no existe en esa terminal, y se abrió la carpeta desde el menú de VS Code.

## Resultado por criterio
- VC-1 (clon limpio): PASA - el clon compiló las dos imágenes desde cero con `docker compose up -d --build` (114 s) sin archivos locales del autor; el índice `vectorstore/` viaja en el repositorio.
- VC-2 (configuración documentada): PASA - `.env.example` lista GEMINI_API_KEY y ENTORNO, y la sección Configuración del README explica cada una.
- VC-3 (arranque con un comando): PASA - `docker compose up -d --build` levantó la API y la interfaz sin pasos ocultos.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró api e interfaz en healthy; http://127.0.0.1:8001/salud respondió estado vivo y modelo configurado, y la interfaz en el puerto 8080 respondió.
- VC-5 (comportamiento verificable): PASA - la interfaz devolvió estado ok con la fuente agente_supervision.py; `python verificar_stack.py` cumplió 7 de 7, con 11 de 11 casos que no dependen del modelo (ver hallazgo 1).
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py proyecto-cris/api:0.3` dio 5 de 5, incluida la imagen, y `docker compose ps -q` no imprimió nada tras apagar.

## Hallazgos
- Hallazgo 1 (VC-5): el README pide correr los verificadores "con el entorno virtual activado", pero no explicaba cómo crearlo ni cómo instalar `requirements-dev.txt`.
  Decisión: aceptado - se agregaron al README los comandos para crear y activar el entorno virtual e instalar las librerías de prueba.
