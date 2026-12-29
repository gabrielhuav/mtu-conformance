# Dictamen editorial simulado de IST · Paper 2 v3.1

**GPT-6.3 Astra Ultra** · Lectura interna de IA de la [Short Communication](../Paper-2-IST-v3.1.pdf). SHA-256 comprobado `CC153357D95935066AB4EF34D32D1071B0C9D12182DF5FD3C1739E8F2D2F7FBB`.

**Juicio científico simulado** · Favorable al arbitraje externo. El manuscrito resuelve las cuatro observaciones de la tercera ronda de Fable.

**Confirmación final privada en Fable** · **APPROVE**.

- **S1 · Resuelta (§4).** El texto identifica la propagación fallida del error y cita a Jahangirova y colaboradores. Las 888 visitas limpias a la fila 45 leyeron el margen izquierdo. En los 533 retornos, la máquina limpia usó la fila 112 y la editada leyó un blanco interior por la 110. La tolerancia local observada deja abierta la intención del diseño. La figura añade la frontera siguiente en el paso 626.
- **S2 · Resuelta (§5).** Tras excluir 34 activaciones sin veredicto limpio, las salidas señalan 2 159 de 2 276 pares y 29 ediciones. Con atascos se llega a 3 882 de 3 999 y 40 ediciones. Con avisos por cortes inconclusos se llega a 4 871 de 4 988 y 43 ediciones. Solo `erase_095` elude las tres políticas. También la revela contar como discrepancia una observación inválida.
- **S3 · Resuelta (§5).** La comparación se restringe expresamente a dos campos en los 604 pares con igual veredicto. Difieren ambos en 509, solo el contador en 85 y solo la cadena en diez.
- **S4 · Resuelta (§1).** Los autores atribuyen el filtro a su propio diseño y dejan abierta su frecuencia en otros estudios. El ejemplo externo trata de exclusiones por tiempo agotado.

**Alcance y límites.** Contrasté el dictamen de Fable con el fuente y las siete páginas renderizadas. Ejecuté `v3experiment.context.check` y reconté S2 y S3 desde los TSV archivados. No repetí JFLAP ni verifiqué las publicaciones originales o la guía vigente. Estimo 2 471 palabras equivalentes al sumar 400 a los 2 071 elementos extraídos con PyMuPDF. Hay 12 referencias. Antes de un envío real corresponde confirmar el formato vigente, la aprobación humana, CRediT y la disponibilidad de los datos.
