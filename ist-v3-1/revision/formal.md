# Cierre de S1 y figura 1 · IST v3.1

**Revisión simulada por GPT-6.3 Astra Ultra.** Comprobé `ist-v3-1/main.tex` y las páginas 4 y 5 de `Paper-2-IST-v3.1.pdf`.

**SHA-256 del PDF** — `CC153357D95935066AB4EF34D32D1071B0C9D12182DF5FD3C1739E8F2D2F7FBB`

**S1 resuelta.** Ejecuté `python -B -m v3experiment.context.check` y comprobé las transiciones con `check_control` sobre `P9/mtu-corregida.jff`. Las 888 lecturas limpias por la fila 45 ocurrieron en el margen izquierdo. En los 533 retornos, la máquina limpia leyó un separador por la fila 112 y la editada un blanco interior por la 110. Hubo 444 lecturas interiores adicionales por la 45 con la edición. La corrección E2 de `P9/main.pdf`, §4.3.2, prescribe escribir el separador. Los datos respaldan la tolerancia local al hueco. El texto identifica la propagación fallida cuando coincide la firma de salida y cita a Jahangirova y colaboradores.

**Figura verificada.** Reconstruí las cinco filas y posiciones de cabeza a partir del texto y los trazos del PDF. Coinciden con `v3experiment/mechanism/example.tsv`. El paso 514 muestra la reescritura y el 626 la frontera siguiente, con el mismo contenido y la cabeza desplazada del índice 4 al 1.

**Límites.** Este cierre usa las observaciones archivadas y el modelo local. No repetí las trayectorias en JFLAP en esta ronda ni evalué S2–S4. La evidencia no determina la intención de diseño de cada rama.

**Confirmación final privada en Fable — APPROVE.** La decisión se limita a S1 y la figura.
