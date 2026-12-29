# Paper 2 · Versión 1 para Information and Software Technology

[Artículo](Paper-2-IST-v1.pdf) · [Fuentes para Overleaf](Paper-2-IST-LaTeX.zip) · [Highlights](highlights.txt) · [Paquete de replicación](Paper-2-IST-replication.zip) · [Selección de revista y requisitos](SELECCION.md)

El proyecto estudia qué información debe conservar un intérprete para detectar diferencias que se borran antes de la salida. El objetivo editorial es *Information and Software Technology* en modalidad de suscripción. La versión anterior de 15 páginas permanece como antecedente en `manuscript/`. Usar **ist/main.tex** para la revisión actual. El repositorio es privado. No se ha enviado el artículo.

## Cómo leer las figuras

- **Figura 1.** En el [simulador](../simulator/MTU.html) elegir `0101` y pulsar **Regla** una vez. El color de cada cinta y la etiqueta T1 a T4 distinguen programa, datos, estado y movimientos. El triángulo señala la posición del cabezal. Un segundo avance resulta en aceptación.
- **Figura 2.** Las dos ejecuciones terminan con el mismo cero después de una escritura diferente. Los datos proceden del [ejemplo de recuperación](../results/recovery.tsv).
- **Figura 3.** Las barras distinguen la detección durante la carga y la que exige pasos interiores. Se usan los resultados emparejados de las tres baterías principales.
- **Figura 4.** La misma selección de una regla anterior ahorra 56 o 28 transiciones según la posición del registro en las [dos serializaciones](../replication/order.tsv).

## Cómo trabajar con la versión 1

Importar el ZIP LaTeX en Overleaf, elegir `main.tex`, pdfLaTeX y BibTeX. La bibliografía numérica utiliza `elsarticle-num`. La salida es una prepublicación de autor. La maquetación comercial corresponde a la editorial.

En una copia de trabajo con Python 3.12 y una distribución TeX que incluya `elsarticle`, ejecutar desde la raíz del proyecto.

```text
python -B ist/build.py
python -B review/check.py
python -B ist/pack.py
```

Para reconstruir también las ilustraciones a partir de los datos, usar `python -B ist/build.py --regenerate` con ReportLab 4.4.9. La preparación del paquete de replicación necesita el repositorio Git y Node.js. [REPLICATION.md](REPLICATION.md) explica las comprobaciones que se pueden hacer tras extraerlo. Se recomienda ejecutar las reconstrucciones en una copia separada para mantener intacta la versión evaluada.

## Control de cambios

El primer corte completo de esta versión se conserva en [14d3ad7](https://github.com/gabrielhuav/mtu-conformance/commit/14d3ad724b9014b1d01dfba0d085be68d1ea0b85). Los controles internos se refieren a los archivos cuya huella identifica cada informe. Todo cambio posterior del PDF requiere volver a comprobar las observaciones afectadas.
