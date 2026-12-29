# Dos programas, un mismo intérprete

Se mantuvo fijo el [prototipo del estudio](../../model/mtu.jff) y se cambió la tabla que debe simular. En cada una de las 511 palabras de longitud 0 a 8 se ejecutaron las dos tablas como máquinas ordinarias y como entradas del prototipo en JFLAP 7.1. El [registro completo](both.tsv) distingue la especificación, las dos ejecuciones directas, las dos interpretadas y los conteos de pasos.

| Criterio sobre las mismas 511 palabras | III-225 | Variante con prueba de blanco |
|---|---:|---:|
| Aceptaciones de la máquina fuente | 247 | 7 |
| Desacuerdos entre fuente y pertenencia a 0⁺1 | 240 | 0 |
| Desacuerdos de veredicto entre fuente y prototipo | 0 | 0 |
| Desacuerdos en número de reglas simuladas | 0 | 0 |

En la [tabla inicial](../../examples/slide225.json) el primer uno después de los ceros lleva al estado final. En la [variante previamente documentada](../../comparison/compare.py) el mismo destino es de comprobación. Una cuarta regla permite aceptar solo al leer blanco, lo conserva y mueve a la izquierda hacia un nuevo final. Este cambio explica las 240 diferencias. En `0101`, las dos máquinas se detienen tras dos reglas. El prototipo acepta la primera entrada codificada en 90 transiciones y rechaza la segunda en 173. En `0001` ambas aceptan y la segunda ejecuta una regla más. En `0000` ambas rechazan. El JFF del prototipo permanece idéntico.

El [control](both.py) reutiliza los generadores, el oráculo de Python y el ejecutor Java del proyecto. Contrasta los veredictos con el predicado matemático y con el [barrido de la máquina histórica](cases.tsv). Se comprobaron 2 044 ejecuciones de JFLAP por corrida. Los 511 pares de la lámina y 63 de la variante ya estaban en [paired.tsv](../../comparison/results/paired.tsv) y se cotejaron por veredicto, pasos y coste. Se añaden 448 pares de la variante, de longitudes 6 a 8. No se presentan las repeticiones como muestras nuevas. El control se limita a veredictos y pasos. El formato histórico carece de un campo de final y no se usó para simular la variante con blanco.

Desde la raíz, con Java 21 y Python 3.12, indicar la ruta al JAR local de JFLAP 7.1.

```powershell
python -B research-audit/course/both.py --jar ../external/JFLAP7.1.jar
```

El control exige las huellas registradas del JAR y del prototipo y contrasta el resultado byte por byte. Para escribir un archivo nuevo, añadir `--out ../replica-tablas.tsv`. El SHA-256 de la tabla es `90b88f6336ce17350a95f8e719d867c8b32977d241ca0f96218c0389fa093111`.
