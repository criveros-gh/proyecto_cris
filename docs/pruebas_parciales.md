# Plan de pruebas parciales

Las pruebas parciales no usan red, clave ni Docker. Se ejecutan con `python -m pytest tests/parciales -q`.
Cada defecto se comprobó con `verificar_defectos.py` sobre una copia del proyecto (el código real no se toca).

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| filtro de inyección | texto o lista de documentos | lista de patrones; (limpios, descartados) | documentos escritos a mano | tests/parciales/test_filtro.py | el filtro deja de pasar el texto a minúsculas | sí |
| armado del prompt | pregunta y documentos limpios | mensajes (sistema y usuario) y mapa de citas | documentos escritos a mano | tests/parciales/test_prompt.py | la etiqueta de cierre del contexto ya no se neutraliza | sí |
| verificación de citas | respuesta y mapa de citas | (válidas, inválidas) | mapa de citas escrito a mano | tests/parciales/test_citas.py | una cita inventada ya no se marca como inválida | sí |
| cálculo de costo | tokens y tarifas | número o None | tokens escritos a mano | tests/parciales/test_costo.py | los tokens de salida usan la tarifa de entrada | sí |
| configuración | variables de entorno | entorno, clave, estado del modelo | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| lógica del servicio | pregunta | (estado HTTP, cuerpo) | servicio falso de respuesta fija | tests/parciales/test_logica.py | una respuesta en revisión devuelve 200 en vez de 202 | sí |

## Cómo repetir cada comprobación

```
python verificar_defectos.py seguridad_prompt.py 'normalizado = texto.lower()' 'normalizado = texto' tests/parciales/test_filtro.py
python verificar_defectos.py seguridad_prompt.py 'return re.sub(r"</?\s*contexto' 'return re.sub(r"<\s*contexto' tests/parciales/test_prompt.py
python verificar_defectos.py recuperacion.py 'invalidas = [n for n in numeros if n not in citas]' 'invalidas = []' tests/parciales/test_citas.py
python verificar_defectos.py registro_rag.py '/ 1000 * tarifa_salida_x1000' '/ 1000 * tarifa_entrada_x1000' tests/parciales/test_costo.py
python verificar_defectos.py servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_config.py
python verificar_defectos.py servicio/logica.py 'return 202, cuerpo' 'return 200, cuerpo' tests/parciales/test_logica.py
```

## Adaptación respecto a la clase

La clase usa una cadena de ejemplo (recuperar, construir_prompt, generar, empaquetar) y el estado de envíos.
Este proyecto es un servicio RAG distinto, así que los componentes son los de su propio código (filtro, prompt, citas, costo, configuración y lógica del servicio).
El método es el mismo: tres o más pruebas por componente, una de contrato y un defecto detectado por cada uno.
