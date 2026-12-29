# Respuesta a la revisión menor de la tercera ronda

[Artículo 3.1](Paper-2-IST-v3.1.pdf) · *Information and Software Technology*, Short Communication. SHA-256 `CC153357D95935066AB4EF34D32D1071B0C9D12182DF5FD3C1739E8F2D2F7FBB`.

## S1 · Tolerancia local y propagación fallida

El [documento público de Rico Espluga, corrección E2](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md#L100) especifica un separador al extender la cinta por la derecha. En la copia experimental se elimina esa escritura. En la nueva [repetición instrumentada](../v3experiment/context/README.md) se observaron las condiciones de lectura en las 204 entradas del primer panel y las 127 del segundo. Las ejecuciones se reutilizan para rastrear el mecanismo, sin aumentar los denominadores.

| Lectura en la máquina original | Panel inicial | Transductores |
|---|---:|---:|
| Fila 45, blanco en el margen izquierdo | 532 | 356 |
| Fila 45, blanco interior | 0 | 0 |
| Fila 110, cualquier blanco | 0 | 0 |
| Fila 112, separador al regresar de la extensión | 375 | 158 |

En las copias con la edición, la fila 110 tomó los 533 retornos en los que la máquina limpia utilizó la 112. La fila 45 leyó además 444 blancos interiores donde la limpia tomó la 47. Véanse [retornos](../v3experiment/context/returns.tsv) y [marcas](../v3experiment/context/reads.tsv). El §4 expresa tolerancia local a la diferencia y habla de propagación fallida con respecto a la firma observada. No atribuimos intención a quien diseñó la transición. La igualdad al terminar una entrada tampoco demuestra equivalencia funcional. La figura añade el límite completo del paso físico 626.

## S2 · Aplicar las mismas políticas a los dos paneles

El §5 excluye explícitamente las 34 activaciones sin veredicto limpio. Sobre las 4.988 restantes se obtiene la siguiente [reconciliación](../v3experiment/transfer/policies.py).

| Política | Señales / consideradas | Ediciones / activadas |
|---|---:|---:|
| Solo salidas | 2.159 / 2.276 | 29 / 44 |
| Incluyendo atascos | 3.882 / 3.999 | 40 / 44 |
| Incluyendo además cortes de presupuesto | 4.871 / 4.988 | 43 / 44 |

La única edición ausente bajo las tres políticas es `erase_095`. También la detectaría contar una ejecución indescifrable como discrepancia. Se ha explicitado esa alternativa. La alarma por corte carece de veredicto semántico.

## S3 y S4 · Comparación y alcance

Se retiró la comparación ambigua entre cinco casos del primer panel y 85 del segundo. En el §5 la exclusividad se refiere a dos campos en 604 pares de igual veredicto. Las tres cantidades, 509, 85 y diez, agotan ese denominador. En el §1 se identifica el filtro como una decisión de nuestro propio experimento. Delgado-Pérez et al. ilustran otra exclusión por desenlace, sin extrapolar la frecuencia de este filtro concreto.

La revisión personal del autor, las contribuciones, la declaración del uso de IA y la autorización para disponer de los materiales siguen pendientes de cara a la revista. Este cierre de observaciones se solicita exclusivamente como crítica simulada.
