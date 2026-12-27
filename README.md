# Conformidad de máquinas de Turing en JFLAP

**Paper 2 · Prototipo privado de investigación · Autor propuesto del manuscrito, Gabriel Hurtado Avilés**

¿Podemos detectar una simulación equivocada incluso cuando el resultado final coincide? Este proyecto surgió en un curso de Teoría de la Computación de ESCOM-IPN. La lámina III-225 mostró dos discrepancias en una máquina universal de cuatro cintas. Aquí se genera un intérprete nuevo para JFLAP 7.1 y se comparan sus configuraciones con las de una máquina ordinaria ejecutada en Python.

[Máquina JFLAP](model/mtu.jff) · [Diseño y argumento de corrección](docs/diseno.md) · [Estudio y resultados](docs/estudio.md) · [Antecedentes y autoría](docs/procedencia.md)

## Un fallo que desaparece

La entrada es `0`. En el primer paso el programa debe escribir `1` sin moverse. En el siguiente escribe `0` y acepta. Una variante experimental del intérprete escribe equivocadamente `0` en el primer paso.

| Instante | Referencia | Variante con fallo |
| --- | --- | --- |
| Inicial | 0 | 0 |
| Tras la primera escritura | **1** | **0** |
| Al aceptar | 0 | 0 |

La posición final de la cabeza, el estado, el número de pasos y el registro de movimientos `SS` también coinciden. El cotejo intermedio localiza la primera discrepancia en la celda cero del paso uno. [Programa](examples/recovery.json) y [trazas medidas](results/recovery.tsv).

## Abrir el ejemplo de clase

1. Abrir [mtu.jff](model/mtu.jff) en JFLAP 7.1. Elegir *Input → Step*.
2. Pegar una de las cadenas completas en la primera cinta y dejar vacías las otras tres.
3. Observar la simulación al entrar a `READY`, `ACCEPT` o `REJECT`. Cada paso de la máquina simulada requiere varias transiciones de la universal.

| Palabra | Contenido inicial de la cinta 1 | Resultado en este prototipo |
| --- | --- | --- |
| `0101` | `i0101p00Nr00c00R01Nr01c00R01Nr01c11R10Ae` | Acepta en q3, 2 pasos simulados y 90 transiciones de la MTU |
| `0000` | `i0000p00Nr00c00R01Nr01c00R01Nr01c11R10Ae` | Se detiene sin aceptar en q2, 4 pasos simulados y 250 transiciones de la MTU |

El programa de la lámina entra al estado final con entrada pendiente. El lenguaje de esa máquina es `0⁺1{0,1}*`. Exigir exactamente `0⁺1` requeriría otra regla que comprobara el blanco. Esta implementación mantiene los nombres y la semántica de los estados mediante una tabla binaria. El formato de entrada cambia con respecto a las máquinas anteriores.

## Reproducir la evaluación

Se probaron Python 3.12.14, JDK 21 y JFLAP 7.1 en Windows. Python solo usa la biblioteca estándar. El JAR se obtiene por separado de [JFLAP](https://www.jflap.org/). Los comandos se ejecutan en la raíz del repositorio. El ejemplo de PowerShell presupone la distribución local del curso y permite sustituir la ruta del JAR.

```powershell
$jar = (Resolve-Path -LiteralPath '..\Listas de ejercicios\1er Lista\JFLAP7.1.jar').Path
python tools/test_study.py -v
python tools/machine.py examples/slide225.json 0101
python tools/study.py "$jar" --out run
```

Usar el ejecutable de Python 3.12 si `python` apunta a otra versión. Para regenerar el modelo ejecutar `python tools/build.py`. El experimento verifica que el modelo versionado coincide con el generador. Para una ejecución breve añadir `--base-only`. Para convertir una máquina ordinaria simple ejecutar `python tools/import_jff.py maquina.jff 0101`. Para la palabra vacía omitir el último argumento.

La [referencia](tools/machine.py) ejecuta la función de transición directamente. El [lector Java](tools/TraceJflap.java) ejecuta el JFF en el motor real de JFLAP. El [experimento](tools/study.py) compara ambas secuencias, genera los cambios experimentales en una carpeta temporal y guarda los resultados. No necesita red durante la ejecución.

## Estado del trabajo

En la ejecución de referencia hubo **759 casos y 2 491 observaciones sin discrepancias**. Se detuvieron 744 ejecuciones. Las otras 15 aportan prefijos de 20 pasos y quedan inconclusas. En las 511 palabras de la lámina, la máquina aceptó 247 y se detuvo sin aceptar en 264. Hay además 13 014 ejecuciones con fallos inyectados y resultados separados por familia. Ver [resumen](results/summary.json).

La evidencia es exploratoria. Se necesita una evaluación independiente en más intérpretes antes de defender una contribución general. No se ha enviado el artículo. El repositorio contiene código nuevo, ejemplos y datos experimentales. Se excluyeron expedientes, entregas, transcripciones y binarios de terceros.
