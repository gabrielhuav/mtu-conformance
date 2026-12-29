# Respuesta de trabajo a la primera ronda

Se evaluó el [original 4.0](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v4.0). Los tres dictámenes son simulaciones de GPT-6.3 Astra Ultra. La revisión se refiere a un manuscrito de investigación. Ni la revista ni revisores humanos participaron.

## Semántica y antecedentes

* [Teoría, punto 1](r1/theory.md). La proposición 3 fija orden de lectura y asignación de los cuatro códigos. En §5.1 se especifican palabra, blancos, origen, cabeza e historial inicial. Los costes se refieren únicamente a esa codificación.
* [Editorial, punto 1](r1/editorial.md). Introducción, §4, §6 y referencias distinguen la procedencia docente, las trazas y la prueba de blanco que Rico Espluga publicó con desplazamiento a la derecha, la reconstrucción que mueve a la izquierda y los recuentos ya públicos en 3.2. Se conservan las diferencias de posición aun cuando coinciden los veredictos.
* §2 sitúa el resultado frente a las razones suficientes para umbrales y la explicación de clasificadores con rechazo. Los dos márgenes distintos y los créditos binarios son las hipótesis que permiten el mínimo. Los destacados distinguen prueba formal de cálculo numérico.

## Qué aporta cada cálculo

* Teoría 2, editorial 2 y [experimentos E4](r1/empirical.md). §7.3 separa conservar una celda, garantizar signos y decidir posibilidad conjunta. Hay cero diferencias frente a máximos marginales para k = 0 y 1 en los 147 límites originales. Se especifica la razón algebraica. El análisis retrospectivo identifica las metas 15–34 en el límite 256 y el único desacuerdo estricto al evaluar el regreso al histórico, en 366. [Registros de ambos sentidos](../sensitivity.csv).
* Editorial 3. El testigo de 452 ahorra 15 celdas. Ningún subconjunto de las parejas terminadas basta. En el registro completo empatan el mínimo de 544 celdas y un testigo de 272 parejas. Se explica el trabajo del receptor y qué sigue teniendo que comprobar. [Prueba de los recuentos, ambas máscaras y el control de parejas](../sensitivity.py).

## Experimentos y reproducibilidad

* E1 y E2. §§7–8 presentan la contabilidad de fronteras y salidas. Disponibilidad de datos separa las proyecciones conservadas y las trayectorias externas, que requieren repetir la ejecución física.
* E3 y E5. §6 explica la compatibilidad, exclusión de la suma binaria y coordenadas de las siete operaciones. Los destacados acotan los errores del palíndromo a su dominio.
* §6 y §8 incorporan una [prueba de portabilidad](../port/README.md) elegida después de leer el problema de Unicode ya documentado en SemVer. Se fijó el [diseño](https://github.com/gabrielhuav/mtu-conformance/commit/c65a273) antes de medir. Requiere decidir qué dialecto debe conservar el cliente. No atribuye un defecto a los motores de Go o de Python.
* Se ajustaron resumen, pie de la primera figura, descripción del uso de IA y referencias públicas de software y datos. El identificador del modelo de Codex procede de los metadatos de la sesión. Los tres dictámenes simulados son independientes entre sí, con la misma familia de modelos. La revisión, contribuciones y aprobación personales del autor siguen pendientes. El depósito de GitHub no tiene DOI.
