# README for IAS · Paper 2 de Teoría de la Computación

Corte de 29 de diciembre de 2026. Se trabaja en español y el artículo en inglés. Gabriel Hurtado Avilés es el autor propuesto. La apertura del proyecto solicitada por el autor abarca la distribución en GitHub. No implica envío editorial, acceso a Classroom para terceros, difusión de trabajos de alumnos ni una nueva licencia.

## Trabajo vigente · Artículo largo 4.1

La [versión 4.0](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v4.0) se conserva. Tras una revisión mayor y dos menores simuladas, se corrigió el texto. Los [tres evaluadores](../paper4/review/README.md) recomendaron APPROVE en segunda ronda y ratificaron el PDF de la revisión a87373e. Es una comprobación mediante IA, ajena a la revista. El mismo PDF se remitió a Fable 5.2 para una evaluación propia. Su dictamen sigue pendiente al publicar 4.1.

* La corrección del programa con prueba de blanco ya estaba publicada por Rico Espluga, con un movimiento final a la derecha. En las mediciones de este artículo la regla mueve a la izquierda. Solo coinciden los veredictos.
* La comparación 452 frente a 551 mide el valor de conservar observaciones sueltas. Para las 147 cotas planificadas, la condición conjunta adicional no cambia la posibilidad de evitar o mejorar ambos errores a k = 0 o 1. En la comparación de regreso al histórico sí cambia una decisión estricta, a 366. Mantener separados los controles posteriores de los planes iniciales. Al completar las ejecuciones también bastan 272 parejas completas.
* En la [extensión de portabilidad](../paper4/port/README.md) se fijó el programa de SemVer y se probaron 15.944 cadenas. Las 5.363 discrepancias de tarea se explican por dos diferencias de dialecto. Se parte de un [problema Unicode conocido](https://github.com/semver/semver/issues/1266). No presentar estos datos como fallos internos de Go o Python ni como tasa de error en producción.


[Manuscrito en inglés](../paper4/article/Paper-2-IST-v4.1.pdf) · [Resumen en español](../paper4/LEEME.md) · [Fuentes](../paper4/article/main.tex) · [Ejecución y comprobaciones](../paper4/README.md) · [Versión pública](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v4.1)

El objetivo es un Research Paper para *Information and Software Technology*. El resultado central es un método para separar conformidad con el programa y corrección de la tarea cuando faltan veredictos. La comunicación breve 3.2 y sus mutaciones quedan como antecedente. Cualquier dictamen previo corresponde a la versión evaluada entonces.

* **Origen y atribución.** Conservar el origen en el curso del autor, la MTU de Copstein y Melo y el diagnóstico y revisión públicos de Juan Diego Rico Espluga. El prototipo del proyecto, la caracterización del ejemplo, los teoremas y los experimentos se documentan aparte. No afirmar prioridad sobre entregas anteriores sin evidencia ni publicar material de alumnos.
* **Distinción esencial.** En III-225 una MTU fiel debe aceptar `0101` con la tabla de tres reglas aunque la tarea pide rechazarla. El cambio de intérprete elimina 248 discrepancias y lleva los errores de tarea de 8 a 240. Exigir el blanco final modifica la tabla fuente. Cuatro intérpretes y dos versiones de la tabla aportan 4.188 ejecuciones y 10.108 observaciones, en un mismo ejemplo.
* **Alcance.** El tope de 452 transiciones y el mínimo de 544 de 1.022 celdas corresponden a dos preguntas distintas sobre esas 511 entradas. Lean comprueba las cotas con referencias fijas y celdas binarias libres, el mínimo y el coste abstracto. No extender la certificación al motor JFLAP. El programa externo de palíndromos aporta 270 errores heredados entre 2.047 palabras, sin repetir la inversión de clasificación. Mantener separadas las predicciones y las comprobaciones posteriores del [diseño](../paper4/design.md).
* **Reproducibilidad.** Usar la [herramienta CSV](../paper4/tool/README.md), el [paquete autónomo](../paper4/archive/README.md), el lanzador `paper4/replay.py` y el generador `paper4/article/build.py --regenerate`. Se comprobaron por separado el recuento sin conexión, la repetición física con las 13 entradas identificadas y las pruebas de Lean 4.12.0. No redistribuir JFLAP o las entradas de terceros en el ZIP. Para una versión distinta generar nuevas huellas y actualizar la referencia del artículo.
* **Pendientes.** Revisar con el autor la interpretación de la clase, las pruebas, las afirmaciones de novedad, CRediT y la declaración de IA. Considerar una replicación independiente fuera del ecosistema JFLAP. Resolver licencia y depósito persistente antes del envío. GitHub proporciona una versión pública sin DOI. No se ha enviado el manuscrito a la revista.

## Antecedente · 3.2

[PDF y criterios editoriales](../ist-v3-2/README.md) · [Auditoría](../research-audit/README.md) · [Verificación completa](../research-audit/replay.md) · [Ejemplo de curso](../research-audit/curso.md) · [Historial](../HISTORIAL.md)

* El objetivo es distinguir la fidelidad de la simulación y la corrección frente a la tarea. En III-225 el lenguaje indicado, la máquina con q₃ final y el intérprete histórico dan tres veredictos. Ver la partición exacta en [three-oracles.md](../research-audit/three-oracles.md). No atribuir la corrección de Diego al autor. Documentar el origen docente, la revisión de Rico Espluga y el rediseño de este proyecto por separado.
* El 97,8 % de recuperación es condicional. Solo quedan 6 de 42 ediciones unarias activas. Sin cambios de movimiento baja a 92,2 %. La prueba de Rodger y Finley es posterior y dirigida, con 298 bloqueos en la fila comparable y ninguna pareja de decisiones. No inferir tasas de defectos naturales.
* El recuento offline y la regeneración desde 12 entradas externas se comprobaron por separado. El servidor de GitHub aloja los paquetes. No hay DOI asignado ni licencia de reutilización decidida. El autor debe comprobar y aprobar los materiales de envío. Los resultados de simulaciones de arbitraje de 3.1 no se trasladan a 3.2.
* Las indicaciones de privacidad y disponibilidad de los apartados históricos corresponden a esas versiones. Mantener los datos de clase sin publicar. No cambiar la visibilidad de otros proyectos ni enviar la versión a terceros sin instrucción.

## Antecedente · 3.1 tras revisión menor

**Cierre científico simulado favorable.** [Fable recomendó aceptar la 3.1](../ist-v3-1/revision/fable/01-cierre.md) tras comprobar S1–S4. Conservar la huella y trabajar desde la [revisión del autor](../ist-v3-1/REVISION_AUTOR.md) antes de cualquier modificación de la versión de envío. No hay dictamen de la revista ni permiso para enviar el artículo o publicar datos.

Usar [el manuscrito y la documentación 3.1](../ist-v3-1/README.md). La tercera ronda de Fable dio revisión menor y se contestó en [S1–S4](../ist-v3-1/RESPUESTA.md). Se entregó la corrección en la misma conversación para confirmación de cierre con los tres controles internos sobre la huella CC153357…FBB. No duplicar solicitudes. Los materiales y las pruebas de la versión 3 permanecen intactos.

En 331 controles limpios, la fila 45 solo lee el margen izquierdo y la 110 nunca se ejecuta. En las copias alteradas hay 533 lecturas interiores por 110 y 444 por 45. Se ha verificado tolerancia local de un hueco provocado por una edición experimental. No atribuir una intención de diseño ni un defecto de esa clase al estudiante. Conservar la referencia a su corrección E2. Antes de cualquier envío real consultar las [verificaciones personales pendientes](../ist-v3-1/REVISION_AUTOR.md).

## Antecedente · Tercera ronda en Fable

Usar la [versión 3](../ist-v3/README.md) y la [respuesta a la revisión mayor](../ist-v3/RESPUESTA.md). La segunda ronda retiró el rechazo. Se comprobó la ruta física de restauración de las filas XML 45 y 47 a la 72. De 375 huecos se repararon 286. En los siete transductores, las 117 terminaciones emparejadas de la edición experimental erase_095 ocultaron una violación interior. Conservar por separado los dos paneles. La [guía](../v3experiment/README.md) documenta qué datos se pueden verificar sin JFLAP.

La tercera versión ya se envió a Fable 5.2. Leer claude-review-v3 en la carpeta de revisión y el final de la misma conversación antes de decidir qué sigue. La evaluación humana, las contribuciones y el depósito siguen pendientes. Las indicaciones de circulación anteriores quedan como historia.

## Segunda ronda · 29 de diciembre de 2026

Trabajar con el [artículo v2](../ist-v2/Paper-2-IST-v2.pdf), la [respuesta](../ist-v2/RESPUESTA.md) y el [registro de los tres dictámenes con adendas](../ist-v2/README.md). La nueva modalidad de IST es Short Communication. Se reenvió a Fable 5.2 en **Paper 2 arbitraje simulado**. Conservar esa conversación y revisar su carpeta de salida cuando esté listo el segundo dictamen. El primer rechazo simulado afecta a v1. No reenviar por duplicado.

En los 204 programas, FC recupera 3.345/3.345 y 408/417, condicionado a activación, terminación y decodificación. Las nueve omisiones de FC ya se distinguen en la carga. En 91 casos nuevos y 69 antiguos, un separador borrado en copias de prueba deja una vista interior inválida y una firma física final idéntica. Todos pertenecen a una edición artificial de la máquina unaria de Rico Espluga. La evidencia no atribuye ese defecto al alumno. Conservar los créditos y la separación entre arquitectura propia, antecedente y alteraciones inyectadas. La validación humana, aprobación y depósito son pendientes de un futuro envío a la revista.

## Antecedente de la primera ronda

El encargo siguiente es una revisión crítica por Claude. Empezar por [el prompt de traspaso](PROMPT_CLAUDE.md). Formar primero un juicio del artículo sin mirar las revisiones previas. A continuación contrastarlo con [los tres controles internos](../ist/revision/README.md). Conservar los archivos originales y escribir las sugerencias por separado.

El manuscrito vigente es [Paper-2-IST-v1.pdf](../ist/Paper-2-IST-v1.pdf), **24 páginas, 26 referencias, cuatro figuras y cinco tablas**. Su huella SHA-256 es `C7FB64865C56193FC9DD7C329202B5506D589C9D36151C21213D3966FF4E99D6`. La versión académica se conserva en el [commit 8cd50fb](https://github.com/gabrielhuav/mtu-conformance/commit/8cd50fb22a3b121a48b474372a08a49e38ffd150). En Git, el borrador de 15 páginas de `manuscript/` y el primer corte de 23 páginas quedan como antecedentes. El expediente de migración excluye esos PDF para evitar confusiones.

## Archivos que importan

| Objetivo | Archivo |
| --- | --- |
| Leer el artículo y proponer cambios | [LaTeX](../ist/main.tex), [bibliografía](../ist/references.bib), [ZIP plano para Overleaf](../ist/Paper-2-IST-LaTeX.zip), [highlights](../ist/highlights.txt) |
| Verificar revista, vía y requisitos | [Decisión y control editorial](../ist/SELECCION.md) |
| Reproducir el ejemplo | [Simulador local en HTML](../simulator/MTU.html), [máquina JFLAP](../model/mtu.jff), [entrada de III-225](../examples/slide225.json) |
| Entender la procedencia | [Curso y práctica](../manuscript/course-notes.md), [créditos](../docs/procedencia.md) |
| Auditar los resultados | [Guía de replicación](../ist/REPLICATION.md), [verificador](../review/check.py), [recuentos](../manuscript/audit.json), [figuras](../ist/figures.py) |
| Revisar el argumento formal | [Demostración](../proof/demostracion.pdf), [simulación](../proof/Simulation.lean), [bloques](../proof/Blocks.lean), [lema de coste](../proof/cost_general/Cost.lean) |

## Decisiones del autor

La revista elegida es *Information and Software Technology*. Según el JCR de 2025 publicado en junio de 2026, su cuartil JIF es Q1 en Ingeniería de Software y Q2 en Sistemas de Información. El autor exige publicación sin coste. Conservar la vía *Subscription* de Elsevier y el color en línea. El artículo utiliza la plantilla numerada `elsarticle`, con firma visible conforme a la revisión simple anonimizada. Los datos confirmados en conversación constan en el encabezado. Primero aparece el Departamento de Sistemas de la UAM Azcapotzalco y después ESCOM-IPN. Conservar los tres correos y el ORCID. El autor declaró ausencia de financiación específica y de conflictos de interés.

El punto de partida fue la lámina III-225 de la Unidad III del curso de TC. El profesor seleccionó y explicó las máquinas y documentó las discrepancias. Copstein y Melo son autores de la implementación histórica. Su informe ya describe la interrupción en `0101`. El curso reconstruye un estado final explícito con aceptación inmediata. Mantener esa precisión. El movimiento estacionario S plantea una cuestión distinta. Juan Diego Rico Espluga publicó una corrección en su práctica 9 y se le acredita como antecedente y comparador. El profesor informa de entregas anteriores de otros alumnos. El orden histórico de las aportaciones individuales no se verificó. El crédito colectivo y la cita del software deben conservarse.

La propuesta usa un control de 20 estados y 100 transiciones. T1 contiene el programa, T2 los datos, T3 el identificador binario y T4 los movimientos. Se comparan la propuesta, Rodger y Finley, Rico Espluga y CS 154. El diseño es propio y se conocían los trabajos previos. La preparación del artículo, el código, las pruebas y las figuras recibieron asistencia de IA, declarada en el manuscrito.

## Qué hay que proteger al interpretar los resultados

- Las 877 entradas comunes producen 2.210 configuraciones por intérprete. Los recuentos de transiciones dependen de las representaciones. Evitar generalizar una ventaja de velocidad.
- D mide aceptación, F incluye la configuración final, T incluye además contador e historial, E agrega la inicial y A incluye todas las vistas. E se reconstruyó retrospectivamente. El salto de D a F en el catálogo aporta 774 pares. De E a A se suman 8, 10 y 0 pares en las baterías principales. La igualdad de variantes detectadas entre T y A se refiere a los pares completados y decodificables. Los prefijos excluidos cambian la pregunta.
- Las discrepancias interiores de la propuesta se concentran en palíndromos e incremento. En la arquitectura unaria solo 1.253 de 4.150 pares fueron evaluables. La condición y los denominadores deben acompañar a cada conclusión.
- Lean 4.12.0 prueba resultados abstractos con hipótesis de fase. No certifica el motor Java. El cambio de orden de la tabla produce ahorros de 56 o 28 transiciones por selección. Los 380 controles con escritura incorrecta también cumplen la predicción numérica. Comprobar costes no sustituye a leer la cinta.
- Los tres controles internos dieron APPROVE para la lectura de Claude tras revisar el mismo PDF. Queda como ajuste opcional repetir la condición de pares completados en el resumen. Los veredictos proceden de IA y no garantizan publicación.

## Privacidad y pasos pendientes

Este paquete incluye los contactos del autor y materiales de trabajo privados. No publicar, depositar, enviar a revista ni compartir con otros sin indicación expresa. Para migrar, usar exclusivamente el paquete de Paper 2. La carpeta general de respaldos de TC contiene historiales y material privado ajeno al manuscrito. No transferirla.

Quedan la lectura crítica de Claude, revisión humana completa de evidencia y texto, validación de autoría y CRediT, declaración de IA ajustada al trabajo realizado, formulario de intereses y depósito autorizado de datos con enlace citable o justificación documentada conforme a la opción C. Los controles sobre filas archivadas no sustituyen una réplica independiente. No se ha enviado nada a Claude ni a la revista.
