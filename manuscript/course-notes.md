# De la Práctica 9 a las pruebas de conformidad

La pregunta surgió en Teoría de la Computación de ESCOM, Instituto Politécnico Nacional. Gabriel Hurtado Avilés seleccionó dos intérpretes para la práctica, explicó sus codificaciones y documentó dos discrepancias en III-225. El ejemplo permite distinguir entre el lenguaje que se desea reconocer, la tabla que se escribe y la ejecución del intérprete.

## Mapa de la Unidad III

| Folios y actividad | Caso | Evidencia que puede comprobarse fuera del curso |
| --- | --- | --- |
| III-196–197 | Una misma regla se representa de cuatro formas. Copstein y Melo colocan la escritura antes del destino. CS 154 invierte ese orden. | [Codificaciones y adaptación de estados](../comparison/README.md) |
| III-198–203, 210–222 | CS 154 acepta `ab`. La tabla se recodifica como `tour` con `a → 0` y `b → 1`. | [Fila `tour_01`](../rodger/results/cases.tsv). Cuatro pasos lógicos y 4 654 transiciones de CS 154. En JFLAP se lee la letra de salida, pues ambos bloques terminales son finales. |
| III-209 | En `ad` y `bb` queda un símbolo sin leer. | [Casos 55 y 56](../comparison/results/batch.tsv). Las etiquetas dicen R, la referencia y CS 154 dan A al cabo de un paso. Son dos discrepancias de etiquetado entre 52 controles separados. |
| III-223–224 | Se contrasta el reconocimiento de bloques de ceros y unos con igual longitud. | Ejercicio de codificación. Este material por sí solo no documenta una batería experimental. |
| III-225–226 | Ejemplo 2 de Copstein y Melo. | [Tabla fuente](../examples/slide225.json) y [filas `slide`](../comparison/results/paired.tsv). Las 511 palabras binarias de longitud 0 a 8 ya forman parte de los 877 pares L/R. |
| Práctica 9, ejercicio 2 | Se prueban los dos modelos, se elige uno y se documentan al menos tres máquinas con seis entradas cada una. | La [implementación de Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) es un antecedente y uno de los tres comparadores externos. |

## Qué demuestra III-225

El [informe de Copstein y Melo, §3.2, p. 4](https://github.com/rcopstein/universal-turing-machine/blob/6103b3a7491a002264da34b404dbf1998778c99c/Report.pdf#page=4) propone palabras de la forma `0⁺1` y ya describe una interrupción para `0101`. Su cadena codifica reglas y palabra sin un campo independiente para el conjunto final. **La reconstrucción docente especifica q₃ como estado final y acepta al alcanzarlo.** Desde q₁ se exige un primer cero, q₂ admite más ceros y el primer uno lleva a q₃. Cada regla conserva el símbolo y avanza a la derecha. Así se reconoce `0⁺1{0,1}*`. Exigir el fin de la entrada tras el primer uno requeriría comprobar el blanco en otro paso.

| Entrada | Fuente y pasos | Copia histórica y transiciones | Rico Espluga | CS 154 | Rodger y Finley | Prototipo |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `0001` | A, 4 | A, 525 | 673 | 6 215 | 395 | 198 |
| `1` | R, 0 | R, 160 | 175 | 852 | 67 | 49 |
| `0101` | A, 2 | R, 419 | 401 | 3 713 | 198 | 90 |
| `0000` | R, 4 | A, 477 | 688 | 5 917 | 421 | 250 |

A indica aceptación y R parada sin aceptar. En `0101` queda `01` al entrar en q₃. En `0000` se alcanza un blanco en q₂ sin regla aplicable. Los cuatro modelos de las últimas columnas coinciden con el veredicto de la fuente. Los recuentos físicos proceden de [los resultados por caso](../rodger/results/cases.tsv). La copia histórica solo motiva el estudio y queda fuera de la comparación de cuatro intérpretes. El coste depende también del formato inicial de las cintas.

La ausencia de una instrucción S en el programa simulado original no interviene en estas dos discrepancias. La revisión de Rico Espluga incorpora S mediante `000` en el campo de movimiento y reserva q₂ para aceptación. Para este programa se intercambian los códigos de q₂ y q₃. El [informe de la revisión, línea 136](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md#L136) reconoce la orientación docente acerca de S. Corresponde a Rico Espluga el crédito de la implementación y sus pruebas. El [generador del estudio](../tools/build.py) produce otra tabla y otra codificación tras consultar los antecedentes.

## Fuentes para citar

- Rafael Copstein y Victor Melo (2016). *Trabalho 3: Linguagens Formais e Autômatos*, §§1–3.2. [Informe](https://github.com/rcopstein/universal-turing-machine/blob/6103b3a7491a002264da34b404dbf1998778c99c/Report.pdf) y [archivo original de cuatro cintas, revisión de 2017](https://github.com/rcopstein/universal-turing-machine/blob/6103b3a7491a002264da34b404dbf1998778c99c/Universal%20Turing%20Machine.jff).
- Ly Nguyen y colaboradores (2018). [*universal-tm*, `src/main.jff`](https://github.com/lyhng/universal-tm/blob/1ddbfb780541eb80e6a4495e223e36cb0e985773/src/main.jff). El [historial del archivo](https://github.com/lyhng/universal-tm/commits/1ddbfb780541eb80e6a4495e223e36cb0e985773/src/main.jff) atribuye sus cambios a Nguyen. Ahmad Yazdankhah firma el [enunciado de CS 154](https://github.com/lyhng/universal-tm/blob/1ddbfb780541eb80e6a4495e223e36cb0e985773/S18-Ahmad%20Y-CS154-Project-V2.pdf), San José State University, primavera de 2018, pp. 2–5.
- Juan Diego Rico Espluga (2026). *Práctica 9. Máquina de Turing universal en JFLAP y en el software interactivo*, ESCOM-IPN. [Archivo de cuatro cintas revisado](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/automatas/practica9/mtu/mtu-corregida.jff).
- Susan H. Rodger y Thomas W. Finley (2006). [*JFLAP: An Interactive Formal Languages and Automata Package*](https://jflap.org/csed/jflap/jflapbook/), Jones & Bartlett, ISBN 0763738344, §9.3.2, pp. 138–141. [Copia histórica del ejemplo de tres cintas](https://github.com/lawrencelin/JFLAP_v8.0/blob/08a3189d33d78a55faa98c2106b746b31078489e/files/ex9-universal.jff).

Se identifican los archivos por revisión y huella. No se encontró un DOI de software en las fuentes examinadas. Las huellas de los comparadores constan en [el resumen](../comparison/results/summary.json) y [el plan de Rodger y Finley](../rodger/plan.md). Se cotejaron las tres con los archivos públicos fijados arriba.

## Control reproducible del antecedente histórico

La versión docente sustituyó los bloques vacíos de JFLAP 6.4 por estados ordinarios. Se cotejaron los 35 identificadores y nombres, el inicio, el final y las 89 transiciones con el XML publicado. La copia docente tiene SHA-256 `7e1d8e316e9bc56a8f081396b39db70d2240724ec87295eaa24a09b1baf5ce91`. La igualdad de esas tablas no establece equivalencia entre versiones de JFLAP.

Para reconstruir la columna histórica sin la copia del curso, descargar el [XML original en bruto](https://raw.githubusercontent.com/rcopstein/universal-turing-machine/6103b3a7491a002264da34b404dbf1998778c99c/Universal%20Turing%20Machine.jff). Desde la raíz del repositorio, ejecutar el siguiente programa con Python 3.12 y la ruta al XML como único argumento. Interpreta cada bloque vacío como un estado, `~` como cualquier lectura o escritura sin cambio y el elemento vacío como blanco. Los otros recuentos se leen del TSV. Para volver a ejecutar esos modelos en JFLAP 7.1 seguir [la comparación](../comparison/README.md) y [el protocolo del libro](../rodger/README.md).

```python
from collections import defaultdict
from csv import DictReader
from hashlib import sha256
from pathlib import Path
from sys import argv
from xml.etree import ElementTree as ET

data = Path(argv[1]).read_bytes()
assert sha256(data).hexdigest() == "57107174a4d707b9e9729f29b2f48e101637eb3a39861358d9e7e61e1f1ac89b"
a = ET.fromstring(data).find("automaton")
names = {s.get("id"): s.get("name") for s in a.findall("block")}
assert len(names) == 35 and len(a.findall("transition")) == 89
start = a.find("block/initial/..").get("id")
final = a.find("block/final/..").get("id")
rules = defaultdict(list)
for t in a.findall("transition"):
    def field(k):
        return [t.find(f"{k}[@tape='{i}']").text or "" for i in range(1, 5)]
    rules[t.findtext("from")].append((field("read"), field("write"),
                                     field("move"), t.findtext("to")))

def historical(word):
    text = "010101001001100101010010011001001001000100111"
    text += "1".join("0" if x == "0" else "00" for x in word)
    tape = [dict(enumerate(text)), {}, {}, {}]
    head, q = [0] * 4, start
    for n in range(1001):
        now = [t.get(h, "") for t, h in zip(tape, head)]
        enabled = [r for r in rules[q] if all(
            x == "~" or x == y for x, y in zip(r[0], now))]
        if q == final or not enabled:
            return names[q], n
        assert len(enabled) == 1
        _, write, move, q = enabled[0]
        for j in range(4):
            if write[j] != "~":
                tape[j][head[j]] = write[j]
            head[j] += {"L": -1, "S": 0, "R": 1}[move[j]]
    raise RuntimeError("Límite de control agotado")

with open("rodger/results/cases.tsv", encoding="utf-8") as f:
    rows = {r["id"]: r for r in DictReader(f, delimiter="\t")}
for w in ("0001", "1", "0101", "0000"):
    r = rows["slide_" + w]
    print(w, r["event"], r["steps"], historical(w),
          r["rico_micro"], r["cs154_micro"], r["book_micro"], r["trace_micro"])
```

## Alcance del cotejo

Se comprobaron las huellas de 14 archivos del inventario docente, incluidos la Unidad III y los registros de ejecución. Se leyeron los folios pertinentes del original editable y la consigna. Un evaluador de XML en Python reprodujo el estado terminal, el veredicto y el conteo de los 37 registros históricos de control, además de las cuatro entradas de la tabla en el prototipo y en el ejemplo del libro. La columna CS 154 procede del experimento archivado. Este cotejo no vuelve a ejecutar el motor Java. Las 18 pruebas de la práctica incluidas en esos registros evalúan veredictos y no acreditan el resultado aritmético de la suma. El programa de [palíndromos de otro repositorio](../source_case/README.md) pertenece a un estudio distinto.

Los controles de procedencia no aumentan el tamaño de la muestra. La historia docente aporta motivación y crédito colectivo al alumnado. Los datos no miden aprendizaje ni establecen prioridad entre entregas. Véase [procedencia y autoría](../docs/procedencia.md) para el alcance de la asistencia de IA y de la revisión del autor.
