# Cuarto intérprete · Rodger y Finley

[Plan](plan.md) · [Resultados por caso](results/cases.tsv) · [Lecturas de cinta](results/views.tsv) · [Ejemplos para JFLAP](results/examples.tsv) · [Resumen](results/summary.json)

## La máquina del libro

Se ejecutó el [archivo ex9-universal.jff](https://jflap.org/jflapbook/files/ex9-universal.jff) de [Rodger y Finley, §9.3.2, pp. 138–141](https://jflap.org/csed/jflap/jflapbook/jflapbook2006.pdf#page=154). JFLAP 7.1 leyó el XML histórico de JFLAP 4.0b10 sin adaptaciones. Se comprobaron las tres cintas, 34 estados, 83 transiciones, inicio q0 y final q33 del intérprete. El archivo de [Emory](https://cs.emory.edu/~mic/cs424/jflap/book/) y el del [repositorio de 2014](https://github.com/lawrencelin/JFLAP_v8.0/blob/08a3189d33d78a55faa98c2106b746b31078489e/files/ex9-universal.jff) coinciden en los 27 999 bytes. El script admite una copia local o descarga el XML de esa revisión y exige la huella SHA-256 del plan. No se redistribuye el JFF de terceros.

Cada estado, símbolo o dirección se representa con tantos unos como indica su índice, contando desde 1. Cada campo de T1 termina con un cero. En cada registro el orden es origen, símbolo leído, destino, símbolo escrito y dirección. La numeración de la máquina fuente comienza por el estado inicial, seguido del final único y de los restantes en su orden de declaración. Los símbolos son blanco, 0, 1 y X. Las direcciones son L, S y R. T2 concatena códigos de símbolos seguidos de cero y representa una palabra vacía con un blanco codificado. T3 se inicia con un solo 1 sin cero final.

El registro de ejemplo del libro que lee el símbolo 3 en el estado 1, escribe el símbolo 5 y permanece en la misma celda al entrar en el estado 2, se probó aparte en JFLAP. Aceptó tras 60 transiciones con el símbolo 5 en la posición correcta. Se usó el código del quinto símbolo solo en esta calibración.

## Cargar los dos casos de III-225

Abrir el archivo original en JFLAP 7.1, elegir *Input → Step* e introducir las tres cintas. Los dos ejemplos utilizan el mismo programa. Las cadenas codifican la tabla de la máquina ordinaria de la lámina.

| Entrada | T1 | T2 | T3 | Resultado |
| --- | --- | --- | --- | --- |
| `0101` | `10110111011011101110110111011011101110111011011101110` | `11011101101110` | `1` | Acepta tras dos reglas y 198 transiciones |
| `0000` | `10110111011011101110110111011011101110111011011101110` | `110110110110` | `1` | Se detiene sin aceptar tras cuatro reglas y 421 transiciones |

## Comparación con las mediciones anteriores

Se cruzaron los 909 pares por programa y palabra con el [TSV previo](../comparison/results/paired.tsv). Se comprobaron la decisión y el número de pasos esperados en las tres mediciones previas, incluida la expansión de S para CS 154. La nueva ejecución fue la de Rodger y Finley. Los 877 pares nativos L/R contienen 442 aceptaciones y 435 paradas sin aceptación. En cada caso el prototipo utilizó menos transiciones que la máquina del libro.

| Intérprete | Cintas | Transiciones en 877 pares | Mediana | Máximo |
| --- | ---: | ---: | ---: | ---: |
| Prototipo | 4 | 120 896 | 96 | 1 171 |
| Rodger y Finley | 3 | 216 166 | 198 | 2 051 |
| Revisión de Rico Espluga | 4 | 482 156 | 492 | 3 015 |
| CS 154 | 1 | 4 170 464 | 3 998 | 37 998 |

Las entradas de Rodger y Finley ya están repartidas en tres cintas al iniciar el contador. Los otros modelos deben preparar su representación de trabajo. Las arquitecturas, longitudes y formatos son diferentes. Estos totales se refieren a las implementaciones completas y a esta selección. No miden tiempo de reloj ni rendimiento general.

| Batería en la MTU del libro | Casos | Reglas de la fuente | Vistas lógicas | Discrepancias | Cortes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Común L/R | 877 | 1 333 | 2 210 | 0 | 0 |
| S nativo | 32 | 32 | 64 | 0 | 0 |
| Programas externos | 83 | 1 041 | 1 124 | 0 | 6 |

En los 32 pares de S hubo 16 aceptaciones y 16 paradas sin aceptar. En la batería externa, 61 aceptaciones, 16 paradas sin aceptar y seis prefijos de 32 reglas. Las 1 124 vistas excluyen las 16 lecturas duplicadas de parada negativa que sí aparecen en el TSV. Una parada sin regla no representa un paso adicional de la fuente. Los conteos no se suman a los estudios previos como muestras nuevas.

## Cómo se recupera la configuración

El [lector Java](RunBook.java) registra q0 con el cursor de T1 en el primer bit de la tabla y q33 para la aceptación. Las vueltas a q0 en registros posteriores forman parte de la búsqueda. Si en q11 se alcanza el blanco después de la última regla, se comprueba la última configuración y se declara parada sin aceptación. Cualquier otro atasco se clasifica aparte. Se verifica cada movimiento efectivo de la fuente mediante la secuencia de posiciones.

El [decodificador](check.py) cuenta los símbolos a partir de los bloques de T2 y exige que el cursor esté al principio de un bloque. El estado se obtiene del primer bloque contiguo de unos de T3. La entrada en q22 añade un blanco a la izquierda y desplaza el origen de T2. La entrada en q30 añade uno a la derecha. Se verifica la longitud del intervalo tras cada paso. El origen así reconstruido depende de esos puntos de extensión. Se comparan estado, coordenada y mapa de todas las celdas no blancas con la referencia directa. Esta prueba se limita a los programas y prefijos observados.

## Reproducción

Desde la raíz con Python 3.12, JDK 21 y el JAR 7.1 usado en los demás estudios, sin desactivar las aserciones. Para la comprobación externa de programas también se utilizan los [importadores de la etapa anterior](../replication/README.md).

```powershell
python -B -m rodger.check 'ruta/al/JFLAP7.1.jar' --verify
python -B -m rodger.check 'ruta/al/JFLAP7.1.jar' --jff 'ruta/a/ex9-universal.jff' --verify
```

La primera opción obtiene el archivo si no está en la caché de trabajo. La segunda usa la ruta indicada. Ambas vuelven a ejecutar las pruebas del libro y comparan los resultados con los archivos del repositorio. Para regenerarlos se omite `--verify`.
