# Contraste del lema general con JFLAP y Lean

[Plan previo](plan.md) · [Prueba en Lean 4.12](../proof/cost_general/README.md) · [Programa reproducible](check.py) · [Datos por tabla y entrada](results/trials.tsv) · [Fronteras lógicas](results/views.tsv)

La pregunta es si la expresión general deducida del coste de búsqueda predice el ahorro medido cuando varían la posición de los registros, la primera diferencia de cada descarte y la continuación del programa. La cota de cinco bits pertenece a la batería experimental. El [teorema](../proof/cost_general/Cost.lean) permite anchos arbitrarios bajo las condiciones especificadas.

## Diseño

En la ejecución limpia el estado inicial lee un 1 y selecciona el registro j. En la variante `read_01_BACK` se permite además que la solicitud de un 0 satisfaga la lectura de un 1. Esto anticipa la selección al registro i en la misma tabla. Las únicas filas de la tabla entre ambos registros pertenecen a otros estados con bits controlados o a una lectura de X en el mismo estado. Una regla para blanco va antes o después del par. El ancho b se fija declarando 2^b estados, aunque algunos no se visitan. Para b=1 el único estado distinto del inicial es final y no se generan reglas salientes de él.

Hay 76 disposiciones de registros. Cada una se prueba aceptando en la primera selección o continuando sobre entradas de uno, dos, cinco o nueve símbolos hasta que el blanco lleva al estado final. Son 380 pares por grupo. La mitad de las 1 520 ejecuciones de la MTU utiliza el modelo limpio. Se compara con la otra mitad mediante las mismas entradas. Las tablas son sintéticas y se construyeron para aislar los términos de la fórmula.

| Resultado | Acciones iguales | Control de escritura distinta |
| --- | ---: | ---: |
| Pares de ejecuciones | 380 | 380 |
| Vistas comparadas | 2 052 | 2 052 |
| Pares con coste predicho exacto | 380 | 380 |
| Pares con todas las vistas iguales | 380 | 0 |

En el primer grupo hubo 76 aceptaciones directas y 304 continuaciones. En 280 pares los descartes evitados tienen posiciones de discrepancia heterogéneas. Se observaron 1 368 selecciones anticipadas. El ahorro acumulado por par varió de 10 a 2 259 transiciones. Al sumar los 380 pares se obtienen 134 872 transiciones de diferencia. Estos totales no predicen una mejora de rendimiento en un programa arbitrario.

**Ejemplo.** En la prueba `b5_k5_x1_i2_a0_n9_c0`, b = 5 y ℓ = 16. El segundo registro se elige en lugar del noveno, con posiciones de discrepancia [6, 1, 2, 3, 4, 5, 6]. Se evitan 7 × 16 + 27 = 139 transiciones de búsqueda y 7 × 16 = 112 de retorno. La máquina continúa nueve veces. El ahorro es 9 × 251 = 2 259. JFLAP contó 3 166 y 907. La salida inmediata del caso correspondiente evita las 139 de búsqueda únicamente.

**Control negativo.** En el segundo grupo el registro adelantado escribe X en lugar de 0. Las ejecuciones avanzan hacia la derecha sin volver a leer las celdas alteradas. Las 380 diferencias de coste esperadas se conservan, pero la cinta diverge a partir de la primera regla. La condición de igualdad de acciones del teorema es esencial para garantizar la igualdad de las vistas.

## Qué comprueba cada herramienta

La referencia de cinta densa comprueba todas las vistas originales. El predictor calcula el coste limpio y se comprueba el coste acumulado de cada prefijo frente a las dos ejecuciones en JFLAP. Con `--lean`, el script añade temporalmente a la fuente formal 380 proposiciones decidibles, una por par con la misma acción. El lado derecho es la resta de los totales medidos en Java. Lean reduce la función formal de ahorro sobre los parámetros de cada caso y comprueba esas igualdades. Se requieren aserciones activas de Python y el compilador Lean con su biblioteca estándar.

```powershell
python -B -m cost_trials.check 'ruta/al/JFLAP7.1.jar' --lean 'ruta/a/lean.exe' --verify
```

Sin `--lean` solo se efectúa el contraste experimental. La versión guardada se comprobó con Lean 4.12.0 y JDK 21. La formalización parte de los costes de fase y la prueba numérica usa observaciones importadas. La interpretación de XML, JFLAP, el generador y el registro de datos permanecen fuera de la base formal.
