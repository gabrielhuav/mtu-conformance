# Paper 2 V2 · Arbitraje de semántica formal y pruebas de software

**GPT-6.3 Astra Ultra** · Revisión interna simulada para *Information and Software Technology*, modalidad *Short Communication*.

**Documento identificado** — `ist-v2/Paper-2-IST-v2.pdf`

**SHA-256 comprobado** — `A37F88D831165B5C3B15F066DE963072757AE27ED5F0DEF6D484010D2D91FE65`

## Dos decisiones

**Dictamen científico simulado para IST — revisión menor.** La separación entre información de salida y validez durante la ejecución tiene testigos concretos. El aporte defendible es localizar una corrupción transitoria que incluso una comparación física muy rica puede pasar por alto. La aportación a la detección de variantes en toda la batería es más limitada. Recomiendo cuantificar esa diferencia y precisar el alcance de la bandera.

**Paso a un nuevo arbitraje crítico de Fable — APPROVE.** La prueba central es correcta bajo las hipótesis escritas. Las precisiones siguientes pueden discutirse ya en ese arbitraje. Esta decisión se refiere exclusivamente a la circulación interna.

## El resultado que más cambia la interpretación

Crucé por caso y variante las filas de `pairs.tsv`, `physical.tsv`, `invalid_exits.tsv`, `clean_exits.tsv` y `posthoc.tsv` en los dos paneles unarios. El denominador más informativo para entender el mecanismo es la activación de **una misma edición**, `erase_095`.

| Panel | Activaciones | Con veredicto esperado | Firma idéntica | Difiere solo el contenido de T2 | Sin veredicto por límite |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nuevo | 180 | 180 | 91 | 89 | 0 |
| Catálogo anterior | 82 | 76 | 69 | 7 | 6 |

Las 180 ejecuciones nuevas sufren la pérdida del separador en una frontera interior. En 89 la cinta sigue siendo inválida al salir. En las otras 91 coincide hasta el relleno de los cuatro búferes. Por tanto, **la comparación de firmas de toda la batería ya detecta esta variante**. La bandera recupera 91 manifestaciones ocultas de un defecto detectable también con otras entradas. El catálogo muestra el mismo patrón. Añadiría al §4 el reparto 91/89 y esta conclusión. Responde directamente a M1 y M2 del dictamen de Claude sobre V1. El reparto 91/478 responde a otra pregunta, condicionada al veredicto esperado entre todas las ejecuciones inválidas.

## Qué prueban las observaciones

- **FC, T, E y A.** En las ejecuciones admisibles verifiqué la inclusión de detecciones, el cálculo de FC mediante F o desigualdad de pasos y el de E mediante T o diferencia en la carga. En el prototipo las celdas se codifican respecto del origen. Compararlas junto con la cabeza equivale a comparar desplazamientos relativos más esa cabeza, pues la traslación es reversible. En unaria T usa posiciones sucesivas y la reconstrucción del origen puede usar anchos anteriores. M3 queda atendida al hablar de información retenida en ejecuciones instrumentadas. Estos resultados no miden el coste de una implementación reducida.
- **Nueve omisiones de FC.** Los nueve testigos de `erase_007` difieren en la vista cero. Dos tienen además secuencias distintas de movimientos. Por ello añadir la carga directamente a FC basta en esta muestra, aunque E, por definición, incluye también T. El cero de A menos E es inevitable una vez que E detecta los 417 casos evaluables. Hay 25 variantes detectadas por F y A en el prototipo y seis en unaria.
- **Controles.** Reconstruí las detecciones de `controls.tsv`. El primer nivel que separa cada par es FC para SS frente a S, T para RL frente a LR y A para las escrituras distintas seguidas de borrado. La palabra «only» del §3 debe entenderse dentro de la cadena D–A. En el último par el contador físico también separa las corridas, con 117 frente a 81 transiciones. Los seis daños exclusivos del registro producen una incoherencia con la cabeza y se clasifican como inválidos. No demuestran suficiencia del contador ni de T.
- **Firma física.** Fijados la prueba y la referencia, si las dos firmas son iguales, cualquier función determinista de esos argumentos devuelve el mismo resultado para ambas. Incluso podría rechazar ambas. El argumento establece indistinguibilidad, sin suponer que esas firmas reconstruyen la cabeza lógica, ni que FC esté definido cuando falla la decodificación. El identificador de la edición, la tabla ejecutada o el historial de validación aportarían argumentos adicionales. Los 91 y 69 testigos sostienen esta afirmación restringida y resuelven la hipótesis de M4.

## Límites y contraejemplos a lecturas más fuertes

La actualización por disyunción conserva por inducción la existencia de una infracción hasta la frontera actual. Las ejecuciones limpias admitidas satisfacen la gramática en todas las fronteras. En cada testigo comprobé un blanco interior entre ceros justo antes de la cabeza, la recuperación de la gramática al sustituirlo por un único uno, el prefijo registrado sin diferencias y la validez gramatical de la salida. Basta esa observación interior para separar cada par.

Recomiendo llamar al bit **indicador de infracción de la gramática de T2** también en la conclusión. Por ejemplo, en `1:00` la cinta cumple la gramática pero la cabeza apunta al segundo cero y el decodificador la rechaza. En los datos, `bb3_0160` con `erase_053` falla por cambio de extensión en el paso 3 pese a que tanto la primera T2 inválida para el decodificador como la T2 final cumplen la gramática. Los archivos no permiten descartar infracciones posteriores entre ambas lecturas. De las 5.237 invalideces nuevas, 3.970 tienen como primer motivo la gramática, 816 el estado, 337 la extensión y 114 la cabeza. Un bit es la memoria persistente adicional tras cada inspección. La inspección y la identificación de fronteras siguen siendo necesarias.

## Comprobaciones y límites de esta revisión

Leí `ist-v2/main.tex`, el protocolo, el dictamen indicado de V1 y el código de puntuación, observación, decodificación y repetición física. Ejecuté en Python 3.12 con `-B` los módulos `v2experiment.analysis`, `v2experiment.flag` y los 12 ensayos unitarios de ambos brazos. Coincidieron los resultados archivados. Reconté por separado las tablas, incluidos los 450.239 contrastes del registro, y contrasté la función de la bandera con un reconocedor por separación en bloques para las 29.524 cadenas de longitud 0 a 9 sobre cero, uno y blanco, con ambos valores iniciales del bit. No hubo discrepancias.

No regeneré las trayectorias Java/JFLAP. Para T1 y T4 el paquete conserva indicadores de igualdad producidos por `Physical.java`. Para T2 y T3 pude cotejar además las cadenas de salida y las posiciones archivadas. La igualdad con la frontera limpia interior utiliza el contraste guardado por `posthoc.py`. La auditoría de las filas y del código no constituye una segunda ejecución del motor. El juicio científico se limita a semántica y pruebas de software.

## Adenda · Versión cerrada

**SHA-256 del PDF verificado** — `C01EC0148993DD7B45D5B4D27E5406EC9F752685E43DA7EDC00D3177A13AF4BB`

Cotejé los cambios en el PDF y en `main.tex` con los registros. Confirmé que las 180 activaciones de `erase_095` violan la gramática, que 89 siguen violándola al salir y que 91 recuperan la firma completa. El texto distingue ya la ganancia por ejecución de la cobertura por variante. También acota la bandera a T2, identifica 3.970 primeras infracciones gramaticales y precisa que FC detecta 43 de 52 casos de `erase_007`. La prueba de indistinguibilidad conserva sus hipótesis. La expresión «Only A» continúa referida a la cadena D–A.

**Dictamen científico simulado para IST — favorable a la aceptación como comunicación breve en el ámbito formal revisado.** Quedan resueltas las objeciones sustantivas de este informe. Se mantienen los límites de verificación indicados arriba.

**Decisión final para el arbitraje crítico de Fable — APPROVE.** Sin bloqueo formal.
