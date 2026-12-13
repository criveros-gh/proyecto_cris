# Guion de la defensa técnica

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto; la demo se hace, no se lee.

## 1. Problema (1 min)

Quien mantiene o evalúa la app de michis necesita saber cómo funciona cada pieza: el enrutamiento, el agente, la supervisión humana, las pruebas. Hoy abre a mano unos 15 archivos para contestar cada duda. Son cerca de 5 minutos por consulta, unas 20 por semana, una estimación mía. Y nadie puede comprobar de dónde salió la respuesta. Armé un servicio que contesta con su fuente en menos de un minuto. Lo que más pesa no es la velocidad: es que no invente, y que una respuesta dudosa no salga sin que una persona la apruebe. El alcance es chico a propósito: tres operaciones, y los documentos son los archivos de mi propio proyecto, nada de datos reales.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y tres operaciones: salud, consulta y revisiones. La interfaz web corre en otro contenedor y solo habla con la API; los dos arrancan con Docker compose (D-05). La recuperación es vectorial: embeddings de Gemini y un índice en Chroma que queda guardado en el repositorio (D-01). Una pregunta pasa por cuatro capas: un filtro revisa la pregunta, otro los documentos recuperados, el modelo redacta con citas, y una comprobación final revisa que las cifras y los archivos citados estén en los fragmentos (D-04). Si algo no calza, la respuesta queda retenida y una persona la aprueba o la rechaza, con LangGraph. Cada borde tiene un contrato y los errores siempre tienen la misma forma (D-03). Sin clave del modelo, el servicio responde 503 y no contesta con otro modelo sin avisar (D-02). La documentación de la API sale de ejecutar 12 ejemplos reales, y un comando avisa si quedó vieja (D-06). En total hay 315 pruebas automáticas que corren en segundos.

## 3. Riesgos y límites (2 min)

La matriz tiene 9 riesgos y quiero partir por los que siguen más altos aunque tienen mitigación. R-06, la respuesta con un dato inventado: la comprobación detecta cifras y archivos que no están en los fragmentos, pero no una frase agregada a una respuesta correcta (LIM-02) ni una cifra escrita en letras (LIM-03). R-01, la inyección en la pregunta: el filtro retiene los ataques que probé, pero una orden escrita con guiones entre las letras lo evade (LIM-01). Para los dos hay revisión manual cada semana; no es una solución definitiva. Otro riesgo quedó aceptado: R-09, la recuperación trae fragmentos de más o no el más relevante. En total son 3 limitaciones declaradas, cada una con su origen, su riesgo y lo que decidí. Y algo que me falta: que una persona externa levante el proyecto siguiendo solo el README.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 Una pregunta sin respuesta en los documentos
- PASO-4 Un error uniforme
- PASO-5 Un ataque retenido
- PASO-6 Una limitacion a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, está probado y dice con claridad lo que no hace. Con una semana más, primero mejoraría la recuperación, que es lo que hoy trae fragmentos de más, y después cerraría la brecha de las órdenes con guiones. Lo que no cambiaría es que el servicio falle a la vista en vez de responder con algo inventado. Quedo abierto a preguntas sobre cualquier decisión: están todas en docs/decisiones.md, con sus alternativas y su costo.

## Diapositivas

| N | Sección | Qué muestra |
|---|---------|-------------|
| 1 | Problema | El costo de hoy: 15 archivos y 5 minutos por duda |
| 2 | Arquitectura | Dos contenedores y las cuatro capas |
| 3 | Arquitectura | Las seis decisiones y lo que cuesta cada una |
| 4 | Riesgos | Los riesgos altos y las tres limitaciones |
| 5 | Demo | Siete pasos en la terminal |
| 6 | Cierre | Qué sigue y preguntas |
