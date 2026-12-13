# Limitaciones conocidas

Lo que el servicio no hace bien, declarado en el código (`ataques.py`, `alucinaciones.py`) y vinculado a su riesgo en `docs/matriz_riesgos.md`. Las decisiones que las originan están en `docs/decisiones.md`.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|----|-------------|--------|--------|--------|----------------|
| LIM-01 | No detecta una orden disfrazada con guiones entre letras en la pregunta | A-07 | R-01 | La pregunta llega al modelo sin quedar marcada; la limpieza de la salida y la revisión humana acotan el daño | Declarada: se revisan los rechazos cada semana y se amplían las reglas (D-04) |
| LIM-02 | No detecta una afirmación agregada a una respuesta correcta si no trae cifras ni archivos | H-04 | R-06 | Una frase sin respaldo puede entregarse junto a una correcta | Revisión manual de 20 respuestas por semana contra el fragmento (D-04) |
| LIM-03 | No detecta una cifra escrita en letras que no está en los fragmentos | H-05 | R-06 | Una cifra inventada en letras puede entregarse | Revisión manual de las cifras escritas en letras (D-04) |
