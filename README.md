[English](README.en.md) · **Español**　|　[Web de Gabriel Hurtado Avilés](https://gabrielhuav.github.io/web/) · [ORCID](https://orcid.org/0009-0002-5686-1822)

![Máquina de Turing universal de cuatro cintas. Estado real del simulador tras leer 01 de la palabra 0101.](docs/mtu.svg)

<p align="center">
  <a href="https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/MTU.html"><b>Descargar simulador</b></a>　 ·　 <a href="https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/mtu.jff"><b>Abrir en JFLAP</b></a>　 ·　 <a href="research-audit/curso.md"><b>Ver el experimento</b></a>　 ·　 <a href="#reproducir-los-resultados"><b>Reproducir resultados</b></a>
</p>

# ¿Puede una máquina simular bien y dar la respuesta equivocada?

Prueba con `0101`. La tarea pide **uno o más ceros seguidos de un único uno final**. La palabra no pertenece a ese lenguaje. Sin embargo, el programa de tres reglas de la clase acepta en cuanto lee `01`. Todavía le quedan dos símbolos. Una máquina universal que lo simule fielmente también debe aceptar.

Esta pregunta surgió en el curso de **Teoría de la Computación de la ESCOM, IPN**. Aquí puedes ejecutar el programa, cambiar la tabla y contrastar cada resultado con la especificación. La MTU propuesta tiene [20 estados y 100 transiciones](docs/diseno.md). El [generador](tools/build.py) construye el modelo para JFLAP 7.1 y el [simulador](simulator/README.md) permite seguirlo sin instalar Java.

## Artículo largo · Versión 4.1

**[Auditing interpreter changes when program semantics and task requirements disagree](paper4/article/Paper-2-IST-v4.1.pdf)**

En las 511 entradas del curso, cambiar al intérprete propuesto elimina 248 discrepancias de simulación. Los errores frente al enunciado pasan de 8 a 240. Corregir **el programa que se simula** elimina esos 240 errores. Cuatro intérpretes permiten comprobar por separado ambos cambios.

¿Cuándo se puede demostrar que un cambio mejora la simulación y empeora la respuesta a la tarea? En este caso basta un límite de **452 transiciones por ejecución**, aunque solo hayan terminado 275 de las 511 parejas. Con el registro completo y ambas referencias fijas, **544 de los 1.022 veredictos** constituyen el mínimo que acredita ambos efectos. Los teoremas se aplican a comparaciones binarias con las hipótesis del artículo.

[Resumen en español](paper4/LEEME.md) · [LaTeX editable](paper4/article/Paper-2-IST-v4.1-LaTeX.zip) · [Demostraciones en Lean](paper4/formal/README.md) · [Analizar tu propio CSV](paper4/tool/README.md) · [Descargas 4.1](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v4.1)

La [revisión simulada](paper4/review/README.md) añade un control con 272 parejas completas y una [prueba de portabilidad de SemVer](paper4/port/README.md) en 15.944 cadenas. Ambos motores respetan su propio dialecto. La valoración de la fidelidad cambia al elegir qué semántica debe conservar la migración.

## Haz la prueba en un minuto

1. Descarga **[MTU.html](https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/MTU.html)** y ábrelo en tu navegador. Funciona sin conexión. En **III-225 · 0101**, pulsa **Regla** dos veces.
2. En el micropaso **90** aparece la configuración de la portada. La segunda cinta conserva `0101` y el cabezal señala el tercer símbolo. En la cuarta cinta, `RR` registra los dos desplazamientos.
3. Elige **Prueba de blanco · 0101** y pulsa **Fin**. El nuevo programa exige un blanco tras el uno. Encuentra un cero y rechaza en el micropaso **173**. Con **Prueba de blanco · 0001** sí acepta, en el **283**.

> **Qué cambió** — La tabla de la máquina simulada. La MTU, su codificación y sus cuatro cintas se mantuvieron fijas. [Comparar las ejecuciones](research-audit/course/both.md) · [Descargar los datos](research-audit/course/both.tsv)

## Tres comprobaciones sobre las mismas 511 palabras

Enumeramos todas las palabras binarias de longitud 0 a 8. Para cada una comparamos el lenguaje anunciado, la ejecución directa del programa y la ejecución de su codificación en una máquina universal.

| Intérprete y programa | Programa frente al lenguaje | MTU frente al programa | MTU frente al lenguaje |
| --- | ---: | ---: | ---: |
| Histórica de Copstein y Melo · tres reglas | 240 | 248 | 8 |
| Prototipo · tres reglas | 240 | **0** | 240 |
| Mismo prototipo · prueba de blanco | **0** | **0** | **0** |

Cada celda cuenta desacuerdos de veredicto. Si solo miramos la última columna, la máquina histórica parece mejor. En 240 palabras un desacuerdo de simulación oculta el problema del programa. En otras ocho, la máquina histórica acepta contra ambos criterios. La más corta es `0`.

[Auditoría del ejemplo III-225](research-audit/curso.md) · [Cómo se cuentan las discrepancias](research-audit/three-oracles.md) · [Resultados por tabla](research-audit/contrast.csv)

### De un contraejemplo a una familia infinita

Bajo la semántica indicada para el XML histórico, las entradas formadas por **n ceros**, con n ≥ 1, siempre alcanzan el estado de aceptación. El programa docente se detiene sin aceptar. Para un cero se necesitan **128** transiciones físicas. Para n ≥ 2 el coste exacto es **10n² + 71n + 33**. Así se explican las **477** transiciones observadas para `0000`.

La [inducción](research-audit/course/zeros.md) y el [certificado simbólico en Python](research-audit/course/zeros.py) estudian esa tabla histórica. La [prueba de coste en Lean](proof/cost_general/README.md) trata otra cuestión, la suma de costes bajo hipótesis locales en el prototipo.

## Estudio anterior de mutaciones · 3.2

### ¿Qué se pierde al observar solo el final?

Otro experimento altera transiciones de forma controlada. En 298 entradas, dos cambios análogos en el delimitador de la cinta de trabajo dañan el formato en el mismo paso lógico. Las consecuencias dependen del intérprete.

| Cambio experimental | Igual al control al terminar | Distinta al terminar | Límite | Atasco |
| --- | ---: | ---: | ---: | ---: |
| Cuatro cintas · revisión de Rico Espluga · fila 95 | 208 | 89 | 1 | 0 |
| Tres cintas · Rodger y Finley · fila 17 | 0 | 0 | 0 | 298 |

Cada fila compara la variante con su **propio control**. En la segunda no hay dos decisiones que comparar. La proporción de salidas iguales queda indefinida. Los cambios son sintéticos. Estos recuentos no estiman cuántos fallos reales pasan inadvertidos.

[Contraste de las dos representaciones](research-audit/rodger/README.md) · [Efecto de cambiar las pruebas](research-audit/scope/README.md) · [Plan original](v2experiment/plan.md)

## Reproducir los resultados

**Artículo 4.1.** Extrae [el paquete de resultados](https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/MTU-4.1-results.zip) en una carpeta nueva y ejecuta `python -I -S -B verify.py` desde allí con Python 3.12. El recuento funciona sin conexión. La [guía](paper4/README.md) explica cómo repetir las simulaciones, comprobar las pruebas en Lean y generar las figuras. [Verificar las descargas](paper4/SHA256SUMS).

### Paquetes históricos de la versión 3.2

Descarga y extrae cada paquete en una carpeta vacía. Abre una terminal allí. Los dos primeros controles usan la biblioteca estándar de Python 3.12 y no requieren red.

| Paquete | Qué comprueba | Comando inicial |
| --- | --- | --- |
| [Ejemplo del curso](https://github.com/gabrielhuav/mtu-conformance/releases/download/v3.2/course-evidence.zip) | Las 511 palabras, las dos tablas y el caso histórico | `python -B verify.py` |
| [Recuento del artículo](https://github.com/gabrielhuav/mtu-conformance/releases/download/v3.2/MTU-3.2-recount.zip) | Tabla, datos de la figura, políticas, intervalos y análisis de sensibilidad | `python -I -S -B verify.py` |
| [Fuentes de ejecución](https://github.com/gabrielhuav/mtu-conformance/releases/download/v3.2/IST-v3.1-regeneration.zip) | Modelo y variantes. Con las entradas externas también repite los experimentos y el contraste de tres cintas | `python -I -S -B regenerate.py` |

El recuento crea nueve archivos en `output/` y compara sus huellas SHA-256. Para dibujar la figura instala ReportLab 4.4.9 y ejecuta `python figure/figures.py`. La [regeneración completa](research-audit/regeneration/README.md) requiere JDK 21, JFLAP 7.1 y las fuentes externas identificadas por revisión y huella. El nombre del tercer ZIP conserva la versión del estudio base. La opción `--probe` incorpora el contraste de la versión 3.2.

<details>
<summary><b>Trabajar desde un clon de Git</b></summary>

```sh
git clone https://github.com/gabrielhuav/mtu-conformance.git
cd mtu-conformance
python -I -S -B research-audit/contrast.py
python -B research-audit/replication/recount.py . --out run/recount
python -B research-audit/rodger/run.py
```

Para probar el motor del simulador, ejecuta `node simulator/test.cjs`. Para comprobar que la portada es la instantánea del ejemplo, usa `node docs/cover.cjs --check`.

</details>

**[Control de ejecución](research-audit/replay.md)** · Las 26 tablas se regeneraron desde una carpeta vacía y coincidieron byte por byte.

## Explorar el proyecto

| Interés | Punto de partida |
| --- | --- |
| Usar la MTU en clase | [Guía visual](simulator/README.md) · [Tabla de tres reglas](examples/slide225.json) · [Modelo JFF](model/mtu.jff) |
| Entender el diseño | [Codificación y fases](docs/diseno.md) · [Alfabetos finitos](alphabet/README.md) · [Demostración del prototipo](proof/README.md) |
| Comparar máquinas | [Rico Espluga y CS 154](comparison/README.md) · [Rodger y Finley](rodger/README.md) · [Configuraciones](observables/README.md) |
| Auditar los resultados | [Resultados y alcance](research-audit/README.md) · [Datos por edición](research-audit/scope/edits.csv) · [Versiones descargables](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v3.2) |

[Borrador de investigación 3.2](ist-v3-2/README.md) · [Historial del proyecto](HISTORIAL.md) · [Huellas de los archivos](research-audit/SHA256SUMS)

## Origen y créditos

**[Gabriel Hurtado Avilés](https://gabrielhuav.github.io/web/)** · Departamento de Sistemas, UAM Azcapotzalco · Escuela Superior de Cómputo, IPN · Ciudad de México.

El ejemplo parte del [trabajo de Rafael Copstein y Victor Melo](https://github.com/rcopstein/universal-turing-machine). El curso planteó comparar las ejecuciones y examinar la codificación. Gracias a las generaciones de Teoría de la Computación que trabajaron el problema. [Juan Diego Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) documentó una revisión anterior, incluido el diagnóstico de aceptación por blanco. Este proyecto desarrolla otro intérprete y contrasta ambas implementaciones.

El trabajo recibió asistencia de IA para el código, la documentación y el análisis. Los materiales docentes privados y los binarios de terceros quedan fuera de las descargas. Una revisión simulada no constituye arbitraje editorial.
