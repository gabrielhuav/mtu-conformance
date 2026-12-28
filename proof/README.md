# Preservación semántica y coste

[Generalización del lema en Lean](cost_general/README.md) · [Contraste de 760 pares](../cost_trials/README.md) · [Anexo formal y experimental](../docs/conformance-appendix.pdf)

[Demostración en PDF](demostracion.pdf) · [Fuente LaTeX](demostracion.tex) · [Cotejo del XML](checker.md) · [Extensión del alfabeto](../alphabet/README.md)

El teorema se aplica a programas bien formados de MT deterministas de una cinta bidireccional y alfabeto finito. La entrada puede ser vacía, el inicio puede ser final y puede haber varios finales. La simulación preserva el estado, la cinta, la posición, los movimientos, la aceptación, la parada sin aceptación y la divergencia. Los límites prácticos de tiempo o memoria producen resultados inconclusos.

## División de las obligaciones

| Afirmación | Evidencia | Límite de la verificación |
| --- | --- | --- |
| Cada guarda del JFF implementa la función de micropaso correspondiente | [check_xml.py](check_xml.py), 18 000 entradas tipadas y 54 alteraciones detectadas | Se asume la interpretación declarada de blanco y comodines |
| La inicialización, el avance y la búsqueda terminan y mantienen la representación | Lemas 1 a 3 y proposición 1 del PDF | Prueba matemática de las fases sobre el XML |
| Una codificación inyectiva de estados conserva búsqueda, configuraciones, veredictos y existencia de todos los prefijos | [Simulation.lean](Simulation.lean) | Modelo abstracto de las fronteras, con cintas funcionales sobre enteros |
| La partición en bloques preserva lectura, reemplazo mediante escrituras descendentes, posición y número de acciones | [Blocks.lean](Blocks.lean) | Ancho positivo y códigos dados. Las hipótesis de la traducción se demuestran en los lemas 4 y 5 |
| El compilador, el generador y el ejecutor concreto coinciden con los resultados predichos | Pruebas con el JAR y conjuntos publicados en este repositorio | Contrastes finitos. El código de Python, el analizador XML y el motor Java no están verificados de extremo a extremo en Lean |

Los dos archivos Lean se verifican de forma independiente con la biblioteca estándar de [Lean 4.12.0](https://github.com/leanprover/lean4/releases/tag/v4.12.0). No usan Mathlib, lemas admitidos ni axiomas propios. Las declaraciones finales imprimen las dependencias lógicas de los teoremas centrales.

```text
lean proof/Simulation.lean
lean proof/Blocks.lean
python proof/check_xml.py --verify-report
python proof/cost.py
```

Para producir el PDF ejecutar `pdflatex -halt-on-error demostracion.tex` desde esta carpeta. El archivo de referencia se compiló con Latin Modern, amsmath, amssymb, booktabs, fancyhdr y hyperref.

## Predicción de coste

Sea `a` el ancho binario de estado, `m` la longitud de la palabra física y `ℓ = 2a + 6` la longitud de cada registro. La puesta en marcha cuesta `2m + 2a + 5` transiciones. Cada regla descartada cuesta `ℓ + p`, con `p` igual al índice del primer bit diferente, desde 1, o `a + 1` si solo difiere el símbolo.

A ese coste se suma 1 si se agotan los registros, `4a + 8` si la regla elegida acepta o `6a + 10 + iℓ` si continúa y la regla ocupa la posición `i` desde 1. La fórmula predice el coste para esta versión del intérprete. Mover una regla frecuente hacia el inicio puede cambiar ese coste sin cambiar el lenguaje.

[El verificador de costes](cost.py) calcula estas cantidades sin ejecutar el JFF. Comprobó exactamente 2 491 lecturas del piloto, 345 fronteras de programas con alfabeto extendido y 909 totales del prototipo en la comparación. Son 3 745 contrastes de conteos, con programas compartidos entre conjuntos.
