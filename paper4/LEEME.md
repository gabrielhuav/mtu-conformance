# Artículo largo de Teoría de la Computación · Versión 4.1

**Gabriel Hurtado Avilés** · UAM Azcapotzalco e IPN ESCOM

[Artículo en inglés](article/Paper-2-IST-v4.1.pdf) · [Fuente para Overleaf](article/Paper-2-IST-v4.1-LaTeX.zip) · [Datos y verificadores](archive/MTU-4.1-results.zip) · [Instrucciones de reproducción](README.md)

## Qué se investiga

Al reemplazar un intérprete, ¿cómo distinguir una regresión de una ejecución fiel que deja a la vista un error del programa? ¿Cuántos veredictos hacen falta para demostrar la diferencia si las ejecuciones no terminan a la vez?

En el ejemplo III-225, la máquina histórica rechaza `0101`, como pide el lenguaje del enunciado. La tabla docente acepta después de leer `01`. Una MTU fiel debe aceptar con esa tabla, aunque la respuesta sea incorrecta para la tarea. Para decidir dónde intervenir hay que registrar los dos criterios.

## Qué aporta la versión larga

* **Un método de comprobación.** [Dos teoremas en Lean](formal/README.md) delimitan las mejoras posibles bajo veredictos faltantes y el mínimo de evidencia necesario para demostrar dos efectos de signo contrario. La [herramienta para CSV](tool/README.md) funciona también con otros sistemas de veredictos binarios.
* **Una caracterización del caso histórico.** La [demostración](historical/README.md) cubre todas las palabras binarias para la tabla fijada. El intérprete acepta uno o más ceros con un uno final opcional. La posición relativa de los dos intérpretes frente al enunciado cambia al ampliar el dominio de longitud máxima tres a cuatro. Esto no se deduce solo de una simulación acotada.
* **Una intervención controlada.** Las [dos versiones del programa](paired/README.md) se ejecutaron en el prototipo, la revisión pública de Rico Espluga, CS 154 y Rodger–Finley. Las 4.188 simulaciones coincidieron con la fuente en 10.108 observaciones. En la MTU propuesta, comprobar el blanco final agrega exactamente 11, 83 u 85 transiciones según la entrada. Lean verifica esta diferencia en el modelo de costes.
* **Un segundo caso público.** En la [tabla palindrome2](cross/README.md), ambos intérpretes heredan 270 errores entre 2.047 entradas. El [análisis por longitud](cross/recurrence.md) explica por qué la proporción de errores tiende a 1/7 entre todas las palabras y a 1/2 entre los palíndromos. Una corrección de la tabla elimina los errores observados. La demostración explica por qué funciona para cualquier longitud.
* **Resultados incompletos.** A las 256 transiciones, las parejas terminadas favorecen al reemplazo en los dos criterios. A las 452 ya se puede demostrar que la simulación mejora y la tarea empeora para el conjunto completo de 511 entradas, cualquiera que sea la resolución binaria de las celdas ocultas. Una vez terminado el experimento, bastan 544 de los 1.022 veredictos de intérprete para justificar ambos signos, conservando las dos referencias de cada entrada.

* **Portabilidad fuera de JFLAP.** Se ejecutó la misma expresión de SemVer en Go y Python sobre 15.944 cadenas distintas. Los dos motores cumplieron las reglas de su propio dialecto. Al cambiar la semántica de referencia se invierte la valoración de fidelidad. [Diseño y recuentos](port/README.md).

## Cómo leerlo críticamente

Entre las MTU, la inversión de resultados procede de un único ejemplo histórico. El segundo caso demuestra la transmisión de errores de la fuente a dos intérpretes fieles. Son fenómenos relacionados y distintos. Las pruebas de Lean no certifican el motor Java ni todas las traducciones XML. Los recuentos proceden de un censo acotado de casos, sin estimar frecuencias en sistemas industriales.

El trabajo se originó en el curso. Se citan la máquina original de Copstein y Melo y el diagnóstico y la corrección publicados por Juan Diego Rico Espluga. Rico Espluga ya publicó una prueba de blanco con desplazamiento a la derecha. Aquí se estudia su variante con desplazamiento a la izquierda. La contribución propuesta se concentra en la MTU del proyecto, el método de comparación, los certificados, la verificación y el análisis matemático y experimental adicional.

Los [cambios de la primera ronda simulada](review/changes.md) separan el valor de conservar veredictos individuales del de calcular qué metas son posibles simultáneamente. En el registro completo también bastan 272 parejas enteras. A las 452 transiciones, las parejas terminadas por sí solas aún no bastan.

## Antes de enviar

La [guía de IST](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors) permite hasta 15.000 palabras para Research Papers, incluidas referencias y apéndices, y contabiliza 200 por cada figura o tabla. El manuscrito se compila con `elsarticle`, resumen estructurado, seis palabras clave, tres figuras vectoriales y seis tablas. Los [cinco puntos destacados](article/highlights.txt) se entregan por separado.

El autor debe revisar la interpretación del ejemplo histórico y de los estados finales, las demostraciones, las contribuciones de autoría y la declaración de IA. El registro de GitHub está versionado. Para un depósito de conservación conviene decidir la licencia, archivar una copia en un repositorio con identificador persistente y actualizar la referencia. No se ha realizado un envío editorial. El dictamen simulado favorable de una versión breve anterior no se aplica a este artículo.
