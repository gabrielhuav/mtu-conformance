# Qué hay en la cinta en cada paso

Este segundo experimento extiende la [comparación de veredictos y costes](../comparison/README.md) a configuraciones de la máquina simulada. Se vuelven a ejecutar los tres JFF para observar el estado lógico, la cinta y la posición del cabezal. Los tres modelos usan representaciones diferentes. Se comparan las configuraciones visibles al completar una regla de la máquina ordinaria, sin exigir que coincidan los pasos internos de los intérpretes.

## Resultados

| Dominio | Pares | Vistas del prototipo | Vistas de Rico Espluga | Vistas de CS 154 | Diferencias al terminar |
| --- | ---: | ---: | ---: | ---: | ---: |
| L y R nativos | 877 | 2 210 | 2 210 | 2 210 | 0 |
| S con traducción a R y L para CS 154 | 32 | 64 | 64 | 96 | 0 |

La primera fila incluye la configuración inicial de cada caso más 1 333 reglas ejecutadas. Los tres intérpretes coincidieron con la referencia en cada vista observada. Las 96 vistas de CS 154 de la segunda fila incluyen 32 configuraciones de estados auxiliares. Cada una se comparó con el programa expandido. Al retener las vistas iniciales y las posteriores al movimiento L de cada pareja R,L quedan 64 vistas comparables con el programa fuente. Los tres modelos también coincidieron en estas 64.

En las 909 ejecuciones por modelo se comprobó además la lectura física terminal. Se observaron tanto el veredicto como el estado simulado, los símbolos no blancos en posiciones relativas al cabezal y la posición reconstruida desde el origen. Con los dos últimos datos se comparó la cinta en coordenadas de la máquina ordinaria. Se verificó que los micropasos hasta la salida coincidan con [paired.tsv](../comparison/results/paired.tsv). Estas 909 entradas replican el conjunto anterior y no deben sumarse como otros 909 casos independientes.

## Cómo se reconstruye una configuración

El lector [Snapshot.java](Snapshot.java) reutiliza el motor de pasos [CompareJflap.java](../comparison/CompareJflap.java). [check.py](check.py) decodifica cada captura antes de contrastarla con la semántica directa de [machine.py](../tools/machine.py). Ninguna celda se rellena con datos del resultado esperado.

| Intérprete | Fronteras de observación | Cinta, cabezal lógico y estado |
| --- | --- | --- |
| Prototipo | `READY` después de preparar la entrada o de ejecutar una regla. `ACCEPT` también representa la última regla. Un `REJECT` conserva la vista anterior. | Cinta 2 con símbolos directos y cursor físico. Estado binario de la cinta 3. La traza de la cinta 4 proporciona un control adicional del desplazamiento. |
| Rico Espluga | `B1 → C1` tras preparar la entrada. `M6 → C7` tras completar el movimiento. Lectura adicional en `ACEPTA` o `C6`. | Bloques de ceros de cinta 2 separados por unos. Los largos 1, 2, 3 y 4 representan 0, 1, blanco y X. El cursor debe coincidir con el inicio de un bloque. La cinta 3 contiene el estado unario, que se traduce con la numeración del codificador. |
| CS 154 | Entrada al bloque exterior `find_state` (13) tras inicializar o restablecer la búsqueda. Lectura adicional en los bloques exteriores 5 y 8. | El prefijo anterior al primer D o N contiene la palabra de trabajo. Los grupos unarios de 1, 2, 3 y 4 unos representan blanco, 0, 1 y X. La marca `h` precede al símbolo actual y sustituye al separador en posiciones interiores. El sufijo tras C codifica el estado. Al terminar, se restauran como unos las marcas `y` del dato y `z` del estado. El cursor físico señala A o R y se comprueba por separado. |

Para cada vista se omiten los blancos conservando la distancia de cada símbolo al cabezal. Por ejemplo, `-1:0,1:X` deja un blanco bajo el cabezal. Esta representación permite comparar el dato sin elegir un origen. Es especialmente útil si una cinta incluye blancos adicionales en los extremos.

**La coordenada de origen se reconstruye por trayectoria.** Se fija en cero la celda visitada inicialmente. Los formatos observados conservan el intervalo representado y, si lo amplían, añaden una celda en el extremo visitado. El decodificador verifica que el intervalo mantenga su tamaño o crezca una posición en un extremo. Cada inserción izquierda desplaza el índice de origen. La coordenada absoluta no puede inferirse de una foto aislada de una cinta blanca. Su comprobación está condicionada a esta convención de extensión y se distingue de la comparación directa del contenido relativo. El procedimiento se limita a estas versiones y programas, con al menos una regla y un final sin salidas.

## Control negativo de la detección

Se usó [recovery.json](../examples/recovery.json) con entrada `0`. Primero se ejecutó el programa sin alterar en los tres modelos. Después se cambió la primera escritura de 1 a 0 **solo en el programa a ejecutar**. Los tres JFF intérpretes y el programa de referencia se mantuvieron intactos. La segunda regla aplicada escribe 0 en cualquiera de los dos caminos y termina en el mismo estado.

| Paso de la fuente | Referencia | Programa perturbado |
| --- | --- | --- |
| Inicial | `0` | `0` |
| Primero | `1` | `0` |
| Segundo y terminal | `0` | `0` |

Los tres modelos reprodujeron el defecto inyectado. El detector señaló el primer paso de la fuente en los tres, aunque el veredicto y la vista completa de salida coincidieron. En CS 154 se observaron también diferencias en los pasos auxiliares de la expansión. La comparación utiliza las coordenadas de la fuente para evitar contarlas como fallos adicionales. Este control evalúa la sensibilidad del detector a un caso conocido y no indica un fallo del intérprete.

## Reproducción

Desde la raíz del repositorio, con JDK 21, Python 3.12 y los [archivos externos de versiones fijadas](../comparison/README.md), ejecutar en PowerShell

```powershell
python -B observables/check.py --jar ../external/JFLAP7.1.jar --rico ../external/mtu-corregida.jff --cs154 ../external/main.jff --verify
```

El programa comprueba las huellas, compila en un directorio temporal, ejecuta 2 733 simulaciones (tres modelos por 909 casos y dos controles) y compara sus archivos con los resultados conservados. Para una carpeta distinta sustituir `--verify` por `--out ../otras-vistas`.

- [summary.json](results/summary.json) distingue las vistas del programa realmente codificado de las alineadas con el programa fuente.
- [observations.tsv](results/observations.tsv) recoge el número de vistas, el primer paso divergente y las cuatro comprobaciones de salida por ejecución. Los indicadores terminales valen 1 ante discrepancia y 0 en caso de acuerdo.
- [examples.tsv](results/examples.tsv) contiene configuraciones decodificadas de la lámina III-225, del ejemplo de CS 154, de un caso con blanco y S, y de ambos controles. El paso cero corresponde a la primera vista completa.
