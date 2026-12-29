# Arbitraje simulado de Information and Software Technology · Ronda 1

**Dictamen único · MINOR REVISION**

**Manuscrito** — *Auditing interpreter changes when program semantics and task requirements disagree*. Research Paper.
**Especialidad** — Semántica operacional, verificación formal y novedad matemática.
**Modelo indicado para la simulación** — GPT-6.3 Astra Ultra. La designación procede del encargo y no dispongo de una certificación independiente de la variante. Este ejercicio no representa a la revista ni constituye una revisión editorial real.
**Versión** — Verifiqué que el HEAD del árbol limpio y la referencia remota `refs/tags/v4.0` coinciden en `4a7efceafe6659d99fd0c39b5112fb2d4dc6839f`. Las líneas citadas corresponden a `paper4/article/main.tex`. El SHA-256 del PDF de 32 páginas es `8bd86ae41ac18c409a9dc89863f39343ee53e73a21432856aae8ef9726f69d5b`.

## Fundamento del dictamen

Recomiendo una revisión acotada. Los dos teoremas centrales son correctos en el modelo declarado. Su utilidad para ingeniería de software reside en precisar qué conclusiones sobreviven al ocultamiento de veredictos y cuánto debe conservar un revisor. El manuscrito delimita con cuidado la elección de semántica, la diferencia entre una discordancia y un defecto, y el hecho de que solo hay un caso empírico de inversión. La intervención sobre la fuente y el segundo programa permiten separar explicaciones rivales. La formulación de una proposición de coste deja abierta una convención de codificación que altera los valores. Se resuelve haciendo explícito el convenio efectivamente usado. No encontré errores que invaliden los resultados registrados.

## Hallazgos por gravedad

### 1. Revisión menor necesaria · Fijar el orden de los bits en la proposición 3

En §5.1, líneas 289–299, se admite cualquier código binario inyectivo de ancho fijo. En §5.2, líneas 325–344, se numeran los estados desde cero. La posición del primer bit distinto afecta al coste de descartar cada registro en (8). Numerar los estados deja implícito cuál de sus bits se escribe primero.

Construí en memoria un ejecutor de cuatro cintas a partir de `model/mtu.jff`, sin usar el generador ni el predictor de costes del proyecto. Conservé las reglas, los enteros asignados y las banderas, y cambié solo el orden en que se escriben los bits de cada estado. Comparé los dos programas en las 511 palabras para cada convenio.

| Entrada | Códigos 00, 01, 10, 11 | Códigos 00, 10, 01, 11 |
|---|---:|---:|
| ε | 47 → 58 (+11) | 45 → 57 (+12) |
| 0 | 82 → 93 (+11) | 81 → 92 (+11) |
| 010 | 88 → 171 (+83) | 87 → 171 (+84) |
| 01 | 86 → 171 (+85) | 85 → 171 (+86) |

Ambos convenios mantienen los veredictos. Para ε, la cuarta regla compara 00 con 10 en el primero y con 01 en el segundo. El descarte cuesta 10 + 1 o 10 + 2. La segunda codificación refuta una lectura de la proposición que admita cualquier inyección. El código efectivo de `tools/machine.py` y `mismatch` en `proof/cost_general/Cost.lean`, líneas 131–133, sí concuerda con la primera columna.

**Reparación comprobable.** Especificar en la proposición que los códigos de q₁, q₂ y q₃ son 00, 01 y 10 en ambas tablas y que q₄ recibe 11 en la revisada. Indicar que el bit más significativo va primero. La proyección de la proposición 2 puede conservar su generalidad. En §5.1 conviene precisar además que la entrada nativa es una palabra en {0,1,X}*, que fuera de ella hay blancos y que la cabeza y el historial empiezan en 0 y ε. El cargador interpreta B como blanco dentro de registros y no lo admite en la palabra. Verifiqué también que los programas sin reglas `ip0Ae` e `ip0Ne` aceptan en 7 y rechazan en 8 transiciones, respectivamente.

### 2. Revisión menor · Diferenciar la aportación de la región conjunta y la de retener celdas

En §3.2, línea 147, ya se reconoce que el resultado decisivo del barrido depende de los signos marginales. Se puede precisar el alcance en §§7.3 y 9, líneas 438–474 y 531–533. Por (4), la factibilidad conjunta requiere exactamente los dos máximos marginales ≥ k y además G₊ ≥ k. Como el valor completo G = 8 sigue siendo factible bajo cualquier máscara de esta suite, la condición adicional es automática para k = 0 y 1. Comprobé en los 147 cortes que ninguna de esas dos decisiones cambia al verificar la condición adicional. La anticipación de 551 a 452 proviene de conservar los veredictos aislados. La garantía universal de signos usa los dos extremos marginales pertinentes.

**Reparación comprobable.** Añadir esta observación en una frase. Para concretar el ejemplo abstracto de §3.2 se puede presentar, identificado como ilustración retrospectiva, un posible regreso del prototipo al histórico en la subsuite {0, 0010} al límite 128. En `research-audit/course/both.tsv` y `cases.tsv`, líneas 3 y 19, los tiempos prototipo/histórico son 82/128 y 144/519. La fila 0 aporta g = −1 y en 0010 ambos veredictos quedan ocultos. Resulta c ∈ [−1,1]. Los dos máximos marginales alcanzan 0, pero S + H = −2 lo impide simultáneamente. Reproduje la respuesta con `paper4/tool/audit.py`. Este ejemplo reutiliza mediciones y exige declarar el cambio de dirección y de suite.

### 3. Revisión menor · Situar el resultado de cardinalidad y limitar dos destacados

En §2, líneas 91–95, la relación con la complejidad de certificados es pertinente. La comparación más próxima para el mínimo de §3.3 incluye las explicaciones de cardinalidad mínima que fijan variables para garantizar una decisión ante cualquier completación. Véanse [Cooper y Marques-Silva, *Tractability of explaining classifier decisions*](https://doi.org/10.1016/j.artint.2022.103841) y, para dos restricciones sobre una puntuación, [*Concisely Explaining the Doubt*](https://link.springer.com/chapter/10.1007/978-3-032-45473-7_11). El segundo problema acota una sola puntuación por ambos lados. Aquí se garantizan dos márgenes distintos y cada revelación aporta un vector de {0,1}². Esa estructura de coste unitario hace posible la fórmula cerrada. La búsqueda fue selectiva y no establece prioridad. Recomiendo explicitar esta relación sin atribuir a esos trabajos la fórmula del artículo.

En `paper4/article/highlights.txt`, líneas 4–5, distinguir el teorema general comprobado en Lean de la instancia numérica extraída en Python, y restringir los 270 errores a las palabras ensayadas hasta longitud diez. La propia recurrencia da 288 errores adicionales solo en longitud once. Posibles sustituciones en inglés que se pueden comprobar contra el material disponible.

- Lean proves the minimum number of verdicts needed to certify opposite gains.
- Both interpreters reproduce 270 palindrome errors through input length ten.

## Comprobaciones realizadas personalmente

- Leí el fuente completo y contrasté el PDF, con inspección visual de las páginas 6–8, 10–11, 13–15 y 21–25. Revisé el cambio de coordenadas entero, los signos en el estrato de conflicto y el argumento de cardinalidad. Los extremos inferiores de S y −H pueden requerir completaciones diferentes. El cuantificador universal permite usarlos por separado. La construcción con min(D,s) créditos compartidos alcanza la cota inferior max(D, 2D−s).
- Con Lean 4.12.0 ejecuté `paper4/formal/check.py` y `paper4/paired/check_lean.py`. Se comprobaron las 13 declaraciones examinadas por el primer controlador y la coincidencia en 147 umbrales. `repairCost` depende de `propext` y `Quot.sound`. También compilé `proof/Simulation.lean` y `proof/Blocks.lean`. Revisé que `Disclosure` conserva las filas y los referentes, que `realize` da una máscara válida y que `minimumDisclosure` cuantifica sobre todas ellas.
- Programé una enumeración independiente para N de 0 a 3. Fijé T por simetría de etiquetas en cada fila, recorrí todas las fuentes binarias y ambos veredictos en {0,1,desconocido}. Para cada tabla enumeré las completaciones y los subconjuntos de celdas visibles. En 6.175 tablas y 30.512 combinaciones con k entre 0 y N + 1, la región exacta, las decisiones y el mínimo coincidieron con las fórmulas. Hubo 1.144 combinaciones con certificado factible.
- Ejecuté con Python 3.12 los controles de `paper4/budget.py`, `witness.py`, `tool/test.py`, `paired/study.py` y `paired/bounds.py`. Confirmé 770 de 785 celdas visibles a 452 y 544 de 1.022 al completarse el registro, así como las sumas emparejadas de costes.
- Verifiqué el informe de `proof/check_xml.py` con 18.000 contextos, 6.838 habilitados y 54 mutantes detectados. Ejecuté `paper4/historical/certificate.py` con diez caminos simbólicos, 2.047 ejecuciones XML y 511 registros archivados. Revisé las sumas de (6) y el cambio de signo de (7) entre m = 3 y 4.
- Inspeccioné la regla 37 de la tabla de palíndromos fijada por huella. Revisé los índices extremos de n = 4, 5 y 6 y las dos clases de simetría fijadas para n ≥ 6. Ejecuté `paper4/cross/recurrence.py` sobre 32.767 palabras por versión y `paper4/cross/audit.py` sobre los 4.221 casos archivados. La contracción de los errores totales por 1/8 y la de la fracción de falsos negativos por 1/2 dan los límites 1/7 y 1/2 con sus respectivos denominadores.

## Límites y criterio de cierre

No ejecuté de nuevo todo JFLAP ni audité línea a línea los lectores Java de terceros. El cotejo de registros no garantiza la semántica del simulador. La enumeración adicional contrasta casos pequeños y la simulación XML independiente comprueba el efecto de la codificación. Las demostraciones generales siguen dependiendo de las hipótesis expuestas. Para cerrar esta ronda bastan la precisión de la proposición 3, una delimitación explícita del valor empírico de cada operación y ajustes locales de antecedentes y destacados. No solicito ampliar la muestra para sostener las afirmaciones actuales.
