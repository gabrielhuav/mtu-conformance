# Cierre de la tercera ronda · versión 3.1 · *Information and Software Technology* · Short Communication

**Manuscrito:** `reenvio-v3-1/ist-v3-1/Paper-2-IST-v3.1.pdf`, siete páginas. SHA-256 comprobado: `CC153357D95935066AB4EF34D32D1071B0C9D12182DF5FD3C1739E8F2D2F7FBB`, el del encargo.

**Fecha:** 29 de diciembre de 2026. Es una crítica hecha por una IA. No equivale a un arbitraje humano ni predice la decisión de la revista. Ninguna persona ha revisado este cierre.

**Alcance:** solo el cierre de S1–S4 del dictamen de la versión 3 y los errores que las correcciones hayan podido introducir.

## Decisión científica simulada: aceptar

Las cuatro observaciones están resueltas y no encontré ningún error nuevo en las cifras. No tengo más objeciones científicas. Quedan tres precisiones opcionales y los trámites que solo el autor puede cerrar, que siguen impidiendo un envío real.

## Estado de S1–S4

| Observación | Estado | Evidencia |
| --- | --- | --- |
| S1. Nombrar el fenómeno y decir si el intérprete tolera el hueco | **Resuelta** | §4, p. 5: «failed error propagation» con cita, y las lecturas de las filas 45 y 110 |
| S2. Aplicar las tres políticas a los transductores | **Resuelta** | §5, p. 5: 29, 40 y 43 de 44 ediciones. Solo `erase_095` escapa a las tres |
| S3. Dos definiciones de «solo» | **Resuelta** | Se retiró la cifra del panel principal. 509, 85 y 10 agotan los 604 pares |
| S4. El filtro es del propio estudio | **Resuelta** | §1, p. 2: «In our own experiment», «without assuming it is widespread» |

### S1, con más detalle

Mi hipótesis de la ronda anterior era errónea en un punto, y los datos nuevos lo corrigen. Supuse que la fila 45 servía al borde derecho de la cinta. Sirve al margen izquierdo.

Recuento propio sobre `v3experiment/context/reads.tsv` y `returns.tsv` ([salida](salida-contexto.txt)):

- **Fila 45 en ejecuciones limpias:** 888 lecturas en las 331 ejecuciones, todas un blanco justo a la izquierda de la primera celda no blanca. Ninguna interior.
- **Fila 110 en ejecuciones limpias:** ninguna lectura. En los 533 retornos tras extender, la limpia lee un separador por la fila 112 y la editada un blanco interior por la 110.
- **Fila 45 en ejecuciones editadas:** 444 lecturas interiores, todas donde la limpia usa la 47 y en la misma coordenada fija que el retorno anterior.
- **Cruces:** los 375 retornos del panel principal coinciden en caso y paso con los episodios del mecanismo, y las 286 marcas también. En transductores, los 158 retornos igualan las 158 capturas inválidas de `erase_095`.

Esto sostiene la lectura que el artículo adopta: en ninguna ejecución limpia aparece un blanco interior en esos puntos, y la edición aprovecha una regla pensada para el margen. La bandera no mide una convención del arnés. El texto no atribuye intención al diseño ni equivalencia en otras entradas, que es lo correcto.

### S2

`v3experiment.transfer.policies` reproduce las tres políticas, y coinciden con las que calculé de forma independiente en la ronda anterior. La frase final de §5 reconoce que contar las lecturas inválidas como discrepancia también expone la edición.

## Errores nuevos

Ninguno en las cifras. Comprobé todas las que cambian respecto a la versión 3: 888, 533, 444, 3 882 de 3 999, 4 871 de 4 988, 29, 40, 43, 4 988 y el desglose de los 604. La nueva fila de la figura (paso 626) corresponde a `example.tsv`, con la cabeza en el índice 1.

## Precisiones opcionales

Ninguna condiciona la decisión.

1. **Fila 110.** El texto no dice que ninguna ejecución limpia la dispara. Es el dato más fuerte a favor de su lectura y cabe en una cláusula.
2. **Resumen.** *Methods* ya no menciona las ediciones de una transición ni cuántas son. *Results* habla de «six of 42 edits» sin haberlas presentado.
3. **Extensión.** El PDF extraído da 2 043 palabras. Con 400 por la tabla y la figura son unas 2 440 de 2 500. No queda margen para añadir sin recortar.

## Qué ejecuté y qué no

- **Ejecutado con Python 3.12.4 y `-B`, solo lectura:** `v3experiment.context.check`, `v3experiment.transfer.policies` y `review/check.py`. Los tres sin error.
- **Recuento propio:** las lecturas y retornos de `context/`, cruzados con episodios, fronteras y capturas.
- **Es revisión de registros, no ejecución del simulador.** Las lecturas de las filas proceden de una repetición en JFLAP que no puedo rehacer: el JAR y el intérprete de terceros no están en el paquete. Tampoco puedo comprobar que las guardas del XML sean las que el registro les atribuye.
- **Sin verificar por mí:** el documento público de Rico Espluga que especifica el separador (corrección E2) y el pasaje de Delgado-Pérez et al. sobre los tiempos agotados. La nota `ist-v3/lit/seguimiento.md` da página y cita literal del segundo. No consulté fuentes externas en esta ronda.
- **Informes internos de 3.1:** no los contrasté. El encargo no lo pedía.

## Trámites, aparte de la ciencia

Sin cambios. Solo el autor puede cerrarlos, y sin ellos el manuscrito no puede enviarse:

- **Aprobación humana.** La declaración de IA sigue diciendo que la revisión espera la verificación del autor.
- **CRediT.** Solo Conceptualization, Methodology y Supervision.
- **Datos.** Paquete privado, sin depósito ni DOI.

## Qué cambiaría esta decisión

Que una repetición en JFLAP no reprodujera las lecturas archivadas de las filas 45, 110 y 112, o que alguna ejecución limpia de otra familia de programas disparase la fila 110 o activase la bandera.
