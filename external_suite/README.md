# Batería externa de máquinas de Busy Beaver

La batería contiene **34 programas distintos**, cada uno con la cinta inicialmente vacía. Sus tablas de transición y dos resultados esperados por programa proceden del [catálogo publicado por Shawn Ligocki el 12 de julio de 2024](https://github.com/sligocki/busy-beaver/commit/094686459c7b46fc7e374dd7bad5ca8a0ecced60). El importador usa únicamente los archivos de texto de esa revisión. No ejecuta código externo. La selección es independiente de los resultados del detector.

## Regla de selección

Se leen todas las filas de los catálogos binarios de dos y tres estados de trabajo. Se requieren la etiqueta `Halt`, una tabla completa sin `---` y un tiempo de parada publicado de al menos dos tercios del máximo de su categoría. La desigualdad se evalúa como `3 × pasos ≥ 2 × máximo`. Este corte prioriza ejecuciones de varios pasos y mantiene acotado el coste de reproducir cada comparación. El umbral es una decisión metodológica de este estudio.

| Catálogo fijado | Filas | Máximo | Umbral | Selección | Pasos totales | Marcas finales totales |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [2x2.txt](https://github.com/sligocki/busy-beaver/blob/094686459c7b46fc7e374dd7bad5ca8a0ecced60/Machines/bb/2x2.txt#L1-L15) | 15 | 6 | 4 | 10 | 50 | 23 |
| [3x2.txt](https://github.com/sligocki/busy-beaver/blob/094686459c7b46fc7e374dd7bad5ca8a0ecced60/Machines/bb/3x2.txt#L1-L26) | 1 379 | 21 | 14 | 24 | 392 | 103 |

Los identificadores codifican el tamaño y la línea del archivo, con numeración desde 1. Entran las líneas 1–10 del primer archivo y las líneas 1–25 salvo la 11 del segundo. Esa línea contiene una regla sin especificar. Tres controles históricos son `bb2_0001` (6 pasos y 4 marcas), `bb3_0001` (21 pasos y 5 marcas) y `bb3_0018` (14 pasos y 6 marcas). Los [registros de dos estados](https://wiki.bbchallenge.org/wiki/BB%282%29) y [tres estados](https://wiki.bbchallenge.org/wiki/BB%283%29) de BBChallenge permiten cotejar los máximos.

## Correspondencia semántica

El alfabeto publicado usa 0 como blanco y 1 como marca. Se mapean a `B` y `1`, respectivamente. En la cinta inicial todas las posiciones son blancas. Cada bloque del catálogo corresponde a un estado de trabajo, del primero al último. Sus dos reglas indican qué escribir, hacia dónde desplazarse y a qué estado pasar al leer 0 o 1. La adaptación mantiene este orden. Los estados de trabajo se renombran `q0`, `q1`, … y se añade el estado terminal sin salidas `H` para representar `Z`. La transición final sí escribe, mueve la cabeza y cuenta como un paso.

El problema original registra la parada y la productividad. En la interfaz del estudio llegar a `H` se cuenta como aceptación por convenio. Las 34 referencias paran. La correspondencia no añade ejemplos de rechazo ni cubre S, X o palabras no vacías. Tampoco permite generalizar a toda la población de máquinas binarias. Las fuentes históricas del problema son [Radó (1962)](https://doi.org/10.1002/j.1538-7305.1962.tb00480.x) y [Lin y Radó (1965)](https://doi.org/10.1145/321264.321270).

El cargador comprueba las 34 parejas publicadas de pasos y marcas con una ejecución directa que usa un conjunto de posiciones marcadas. El límite local es 32. La batería suma **442 pasos y 126 unos**. El programa de 21 pasos necesita un límite superior al de 20 del piloto. Si se agota un límite, el prefijo no constituye un rechazo. Los conteos publicados sólo verifican pasos y marcas. El catálogo no ofrece una referencia externa de la posición del cabezal ni de todas las celdas intermedias.

## Reproducción

Desde la raíz del repositorio con Python 3.12, sin paquetes adicionales

```powershell
python -B -m external_suite
python -B -m unittest -v external_suite.test_import
```

La primera ejecución descarga los dos textos en `external_suite/.cache/`, excluida de Git. Para uso sin red se pueden colocar ahí los dos archivos con sus nombres originales en formato *Raw*. La comprobación de los bytes se realiza antes de interpretar los textos.

| Archivo | SHA-256 |
| --- | --- |
| `2x2.txt` | `ad35a510f64d495e0df109e0c655ba10c64b35a737ad2b06bd7eceb6b675d746` |
| `3x2.txt` | `03edab5e7783f0ef31bdd4430c7d830e63dfe946aa6e68c6a344ff79413d3cae` |

Para consumir la batería desde otra rutina de Python

```python
from external_suite import cases, witnesses

known = witnesses()
for tag, machine, word in cases():
    encoded = machine.encode(word)
    print(tag, len(encoded), known[tag]["steps"], known[tag]["ones"])
```

`cases()` genera tuplas con identificador, instancia de [Machine](../tools/machine.py) y cadena vacía. `witnesses()` devuelve por identificador los campos `states`, `line`, `steps` y `ones`. Se exponen por separado para que la evidencia publicada permanezca distinguible de las mediciones del experimento.
