# ¿Se repite la recuperación en otros programas de cinta?

[Plan anterior a las mediciones, 6d48d79](https://github.com/gabrielhuav/mtu-conformance/blob/6d48d79/independent/plan.md) · [Control limpio](results/baseline.tsv) · [Resumen](results/summary.json) · [Pares a 32 pasos](results/pairs32.tsv) · [Testigos](results/witnesses32.tsv)

**Sí, en dos de siete programas, uno de cada colección.** De 9 427 pares que terminaron en ambos lados a 32 pasos, 18 presentaron una discrepancia intermedia que desapareció por completo al terminar (0,191 %). Diez corresponden al incremento binario y ocho al borrado del primer símbolo. Las dos formas de observación detectaron las mismas 73 variantes distintas en el conjunto. El aporte adicional consiste en identificar ejecuciones afectadas y localizar cuándo difieren.

## Procedencia y controles

Se obtuvieron las tablas de incremento binario y duplicación unaria de [Fabio Massaioli](https://github.com/fbbdev/turing/tree/3a223046b257668d361780622c81f5a0a88cef9f/examples) y cinco JFF de [Vishal Snedan Robertson](https://github.com/Robetron/Turing-Machines-JFLAP/tree/4e4174775e311a3229af32cf8b67fc9bbb24226f). El [plan](plan.md) fija revisiones, huellas, entradas y adaptaciones. El lector [programs.py](programs.py) interpreta las tablas como datos. No ejecuta código de esas fuentes ni las incluye en el repositorio. Se comparan traducciones a una semántica común. La llegada a `halt` en las dos primeras tablas significa que el cálculo terminó satisfactoriamente bajo la convención de este estudio.

Las 127 entradas dieron la cinta de salida esperada en la ejecución directa dentro de 256 pasos. Se comprobaron símbolos y posiciones, incluidos los ceros iniciales del incremento, el desplazamiento del resultado y la salida vacía. [baseline.tsv](results/baseline.tsv) incluye las entradas traducidas. En Robertson, `0` y `1` pueden representar a y b, mientras que `X` representa el separador aritmético o la marca de inversión, según el programa.

La MTU limpia ejecutada en JFLAP 7.1 coincidió con la referencia en **1 598 vistas** hasta el paso 32 y **1 699** hasta el 64. Al primer límite se observaron 121 aceptaciones y 6 prefijos. Al segundo hubo 126 aceptaciones y un prefijo. La duplicación de cuatro unos necesita 65 pasos en la referencia. Se conservó el corte previsto a 64.

## Comparación emparejada

Se verificaron las huellas de las [82 variantes](../replication/results/variants.tsv) de la replicación y se ejecutaron 82 × 127 = **10 414 pares**. Cada cambio afecta a una transición del intérprete. El análisis a 32 pasos recorta los registros obtenidos a 64, por lo que los dos análisis comparten casos. Los observadores reciben distintas selecciones de la misma traza.

| Observación | Discrepancias a 32 | Discrepancias a 64 | Variantes distintas en cada límite |
| --- | ---: | ---: | ---: |
| Solo veredicto | 1 579 | 1 685 | 54 |
| Fase, estado, cabeza y cinta finales | 3 906 | 4 104 | 73 |
| Terminal anterior más pasos e historial de movimientos | 3 910 | 4 108 | 73 |
| Inicial, cada cuatro pasos y terminal | 3 926 | 4 124 | 73 |
| Inicial, cada dos pasos y terminal | 3 928 | 4 126 | 73 |
| Todas salvo la inicial, conservando la terminal | 3 920 | 4 118 | 73 |
| Todas las vistas | 3 928 | 4 126 | 73 |

| Programa | Entradas | Pares terminados a 32 | Censurados | Terminal completo | Todas las vistas | Adicionales |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Incremento binario | 30 | 2 346 | 114 | 791 | 801 | 10 |
| Duplicación unaria | 4 | 156 | 172 | 44 | 44 | 0 |
| Suma unaria | 9 | 729 | 9 | 276 | 276 | 0 |
| Resta unaria | 10 | 456 | 364 | 198 | 198 | 0 |
| Inversión | 14 | 1 030 | 118 | 581 | 581 | 0 |
| Inserción | 30 | 2 340 | 120 | 964 | 964 | 0 |
| Borrado | 30 | 2 370 | 90 | 1 056 | 1 064 | 8 |

El corte a 32 dejó 987 pares censurados, de los que 679 ya diferían en el prefijo común. El [corte a 64](results/pairs64.tsv) dejó 561, con 505 diferencias de prefijo y 9 853 pares terminados. Ningún prefijo inconcluso se calificó como rechazo. La ejecución más extensa de una variante requirió 31 623 transiciones de JFLAP, dentro de la cota de 100 000. Los [testigos a 64](results/witnesses64.tsv) coinciden exactamente con los [testigos a 32](results/witnesses32.tsv).

## Por qué desaparece la diferencia

**Análisis posterior a las mediciones.** En los 18 casos la primera diferencia se restringió al contenido de la cinta. Las explicaciones siguientes se derivaron al inspeccionar los testigos y las reglas. La prueba local `test_posthoc_recovery_cases` coteja los casos predichos, la primera discrepancia y la detección por cada frecuencia de muestreo.

### Incremento binario

En `inc_0`, la variante `write_00_B` reemplaza por blanco el cero que debía conservar en el primer paso. Al regresar, el acarreo escribe 1 y se desplaza a la izquierda tanto al leer un cero como al leer blanco. La diferencia desaparece. La ejecución termina en ambos lados al paso 4 con un 1 en la celda cero y movimientos `RLLR`.

En la batería, este mecanismo explica exactamente las palabras con **un único cero**. Sin ceros el fallo no se activa. Con más de uno, persiste al menos otro cero borrado a la izquierda y la vuelta al inicio termina antes. Para una palabra de longitud n con un único cero en la posición j, contando desde 1, la primera diferencia aparece al paso j. Se completan n lecturas a la derecha, un paso para volver desde el blanco y n−j pasos de acarreo sobre los unos del sufijo. El último paso con diferencia es 2n+1−j. El siguiente restaura la celda.

El intervalo contiene 2(n−j+1) vistas consecutivas. Siempre incluye un paso par. El muestreo cada cuatro pasos perdió dos casos, `0` y `10`. Las longitudes de 1 a 4 aportaron 1+2+3+4 = 10 casos.

### Borrado del primer símbolo

En `del_0`, el cambio `copy_0_1` carga un 1 en vez de 0. El primer paso del programa borra la celda en ambos casos. Tras tres pasos ambos aceptan con cinta blanca y movimientos `RLS`. La única oportunidad de detectar el problema es la vista inicial.

Si el símbolo sustituido aparece únicamente en la primera posición, el sufijo queda intacto. Si también aparece después, la salida difiere. Con `copy_0_1` y `copy_1_0` se observaron dos palabras por longitud, ocho en total. Este resultado explica por qué perder la frontera inicial afecta a esta tarea y por qué conservarla cada dos pasos fue suficiente en esta batería.

## Reproducción

Desde la raíz del repositorio, con Python 3.12, JDK 21 y el JAR local de JFLAP 7.1, ejecutar en PowerShell.

```powershell
$jar = (Resolve-Path -LiteralPath '..\Listas de ejercicios\1er Lista\JFLAP7.1.jar').Path
python -B -m independent.test_protocol -v
python -B -m independent.study "$jar" --verify
```

Las pruebas locales revisan los adaptadores con ejemplos sintéticos, las cotas y las tablas publicadas. La segunda orden descarga las siete fuentes en memoria, comprueba sus huellas y compara la repetición byte por byte con los archivos de resultados. La opción `--local carpeta` permite proporcionar los siete archivos originales en una única carpeta en lugar de descargarlos. Para generar resultados en otra ubicación, sustituir `--verify` por `--out independent/run/new`.

No hubo cambios al plan de medición. Las familias comparten intérprete y operadores. Las diferencias por entrada y las variantes no son ensayos independientes. Un caso adicional en una variante ya detectada en otra entrada no amplía la cobertura global de variantes. La frecuencia de muestreo se evaluó sobre las trazas recogidas, sin medir ahorro de tiempo en una captura selectiva.
