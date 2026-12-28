# Arbitraje simulado del Paper 2

**Ejercicio interno del 28 de diciembre de 2026 · Sin envío editorial**

[Paquete para el árbitro](paper-2-review.zip) · [Artículo sin firma](../manuscript/paper-2-anonymous.pdf) · [Primer dictamen](referee-methods.md) · [Segundo dictamen](referee-integrated.md)

## Decisión simulada

El primer dictamen propuso **revisión mayor** del método y los resultados disponibles antes de integrar el artículo. La segunda lectura del manuscrito completo propuso **revisión menor del contenido científico**. El mismo agente de IA realizó ambas lecturas. El ejercicio adopta como referencia al público de *Information and Software Technology*. No permite estimar una probabilidad de aceptación.

El argumento central es verificable por entrada. Si el objetivo es detectar alguna vez cada variante alterada, la observación de todos los pasos no añade variantes al registro terminal con historial en los pares evaluables de las tres baterías externas. Si el objetivo es localizar el fallo en una ejecución concreta, conservar la carga y los pasos interiores sí aporta ejemplos que se perdían. La comparación con una prueba de solo aceptación da un resultado diferente.

## Respuesta a los dictámenes

| Observación | Cambio incorporado al primer borrador |
| --- | --- |
| Separar carga, historial y pasos interiores | El resumen y las secciones 3.4 y 4.3 presentan cinco observadores anidados. Los pasos interiores añaden 8, 10 y 0 pares. |
| No confundir pares con variantes | Se explicitan los conjuntos idénticos de 47, 73 y 11 variantes para los dos observadores comparados. El paso de veredicto a configuración final sí cambia de 39 a 47 en el catálogo. |
| Informar exclusiones | La sección 4.4 presenta el denominador de cada batería, los prefijos divergentes y las vistas inválidas. En el intérprete unario se pudieron comparar 1.253 de 4.150 pares. |
| Precisar referencia y límites | La sección 3.4 identifica la traza directa de la fuente, la validación previa del modelo limpio y las cotas de mutación. El piloto queda separado en 3.2. |
| Probar el efecto del orden | En 5.3, la repetición con la tabla publicada reduce de 56 a 28 el ahorro por selección. El total pasa de 1.736 a 868 sin cambiar las 414 vistas. |
| Medir el coste de observar | La sección 5.4 incorpora cinco procesos de Java y la dispersión de las diferencias emparejadas. El coste de T4 sigue siendo común. |
| Concretar el uso y el alcance | La sección 6.1 describe qué guardar para reproducir una escritura. Las secciones 4.5 y 6.2 localizan los efectos en tareas concretas. |
| Completar la presentación | Se añadieron llamadas a las cinco tablas y dos figuras. Se comprobaron las 24 referencias citadas, las dos versiones del PDF y la lectura de los datos sin acceso al repositorio. |

## Prueba del paquete

Extraer [paper-2-review.zip](paper-2-review.zip) y abrir `review/REVIEW.txt`. La copia sin firma conserva las referencias de software por atribución. Es posible identificar indirectamente el curso. Se excluyen documentos de Classroom, correo, modelos ajenos y el JAR de JFLAP.

Desde la raíz del repositorio se puede volver a preparar la entrega con Python 3.12 y biblioteca estándar.

```text
python manuscript/build.py
python review/check.py
python review/package.py
```

La primera orden necesita pdfLaTeX. La última empaqueta los archivos enumerados, registra sus huellas y extrae el ZIP en una carpeta temporal para comprobar las tablas 2 a 5 y los controles a partir de las filas guardadas. Para volver a ejecutar los experimentos completos se necesitan los componentes indicados en el [repositorio](../README.md).

## Antes de una revista real

- El autor debe comprobar las contribuciones, el manuscrito, la evidencia y las referencias. Faltan confirmar filiación, contacto, autoría, financiación, intereses y declaración de IA.
- Preparar un depósito citable con acceso de revisión y comprobar los permisos de redistribución. El ZIP permite auditar los datos registrados. La réplica por un equipo independiente continúa pendiente.
- Verificar el alcance, la ruta sin cargos obligatorios, el cuartil de la categoría JCR elegida y la [guía editorial vigente](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors) antes de decidir el envío.
