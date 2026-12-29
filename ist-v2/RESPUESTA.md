# Respuesta al dictamen simulado de la primera versión

**Manuscrito revisado** · [What can an interpreter test miss when final tapes and step counts agree?](Paper-2-IST-v2.pdf) · *Information and Software Technology*, Short Communication.

SHA-256 del PDF revisado `C01EC0148993DD7B45D5B4D27E5406EC9F752685E43DA7EDC00D3177A13AF4BB`. Se conserva la primera versión de 24 páginas en el expediente histórico. La revisión plantea una pregunta más acotada. ¿Qué se pierde al sustituir las observaciones intermedias por la configuración final y el contador de acciones?

## Cambios frente al dictamen de Fable

| Objeción | Cambio y evidencia |
|---|---|
| M1 · Detección por variante | En los paneles anteriores F y A coinciden en 47 y 73 variantes y en 571 y 260 celdas programa por variante. En los dos nuevos coinciden en 25 y seis variantes elegibles. Los 91 testigos recuperan ejecuciones de una variante ya detectable en otras 89 entradas. Véanse §§3–4 y [recuento](../v2experiment/analysis.json). |
| M2 · Concentración | La ganancia antigua de ocho y diez pares se limita a tres variantes de palíndromos y una de incremento. En el panel nuevo se informan los nueve fallos de FC en una única edición y los 91 testigos de una segunda. No hay 91 defectos. |
| M3 · Historial | Se separan F, FC, T, E y A. Los 14 incrementos antiguos de T sobre F se explican por el contador. En el nuevo lote unario T añade dos sobre FC. Ambos difieren ya en la carga. La historia unaria se reconstruye durante la ejecución. La cinta cuatro sigue presente y validada en el prototipo. No se midió un ahorro de tiempo. Véanse [testigos](../v2experiment/unary/external/witnesses.tsv) y [controles construidos](../v2experiment/controls.tsv). |
| M4 · Denominador unario | El cero antiguo se contextualiza con los 379 pares elegibles activados. El estudio nuevo tiene 7.536 activaciones y solo 417 elegibles. De las 5.237 inválidas, 478 acaban con el veredicto esperado. En 91 coinciden los cuatro buffers, todas las cabezas, el control y los dos contadores. En el catálogo antiguo son 69 de 343. La recuperación física es exploratoria. [Auditoría](../v2experiment/flag.py) y [criterios de comparación](../v2experiment/unary/README.md). |
| M5 · Novedad | El §1 distingue frecuencia, selección de estado y propagación fallida. Cita a Xie y Memon (2007), Li y Offutt, Gay et al. y el preprint de Jahangirova et al. El alcance específico es la descomposición del historial y el sesgo de descartar estados inválidos recuperados. No se reivindica prioridad de una bandera persistente. [Nota bibliográfica](lit/VERIFICACION.md). |
| M6 · Lema de coste | Se retiraron RQ3 y las proposiciones anteriores del texto breve. El argumento del §4 solo concierne a funciones deterministas de la firma indicada con prueba y referencia fijas. El material previo de Lean y [comprobación XML](../proof/check_xml.py) queda fuera de las afirmaciones nuevas. |
| M7 · IA | El método identifica la asistencia en implementación, experimentación y tratamiento de los datos. Se identifican la ayuda con la figura y el arbitraje simulado. El autor conserva la decisión y la responsabilidad de la validación. |

## Experimento solicitado

Se fijaron el [protocolo](../v2experiment/plan.md) y los [204 programas](../v2experiment/programs.tsv) en el commit privado `f3152b93fe94ddf3607c773abe8855e829f4763c` antes de los dos lotes de variantes. Es un registro interno diseñado tras conocer los resultados anteriores. Ninguna fila procede de la simulación exploratoria del árbitro. Las 204 tablas son distintas, de una misma colección. Se eligieron entradas por duración y terminación. Los resultados se limitan a esa selección.

- En el prototipo, 3.345 de 3.345. El intervalo 100–100 % es degenerado. Hubo 1.335 cortes, todos con diferencias de prefijo.
- En la máquina unaria, 408 de 417, intervalo percentil del 95 % de 96,4 a 99,1 %. Solo seis de 42 variantes activadas tienen algún caso elegible. FC resuelve 43 de 52 para `erase_007`.
- Se cumple el umbral condicionado de cada panel. La sensibilidad de 408/5.654 da 7,2 % cuando cada invalidez cuenta como señal y no se asigna crédito a FC por esas filas. No estima aciertos en casos sin comparación válida.
- Se examinaron posteriormente la carga junto a FC, las firmas físicas ampliadas, la gramática y los casos diseñados. La bandera registra una infracción que el decodificador ya puede reconocer. No sustituye al decodificador ni comprueba toda clase de invalidez. Las 180 activaciones de `erase_095` quedan fuera del criterio primario. La alteración se introdujo en copias de prueba.

## Trámite editorial

Se mantiene la clase Elsevier `elsarticle` y se adopta el formato breve previsto por la [guía de IST](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors). El PDF tiene siete páginas, 11 referencias, una tabla y una figura vectorial rotulada, además de cinco destacados editables. La extracción del PDF cuenta 2.003 elementos separados por blancos, incluidas firmas, pies, tabla y figura. Al cargar otras 400 palabras por las dos piezas da 2.403. Es una estimación conservadora.

**Pendientes antes del envío real**. Gabriel debe verificar y aprobar el contenido, contribuciones y declaraciones, incluido el uso de IA. Preparar el depósito citable de los materiales redistribuibles y la referencia de datos o documentar una restricción real admitida por la revista. La copia privada aún no tiene DOI. No se ha firmado en nombre del autor. El envío a Fable es una revisión interna.
