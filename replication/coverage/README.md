# Activación de transiciones e infección inmediata

Este análisis posterior al [experimento](../README.md) separa la falta de cobertura de los casos en que una alteración interna pasa inadvertida. Usa los [6 806 pares originales](../results/pairs.tsv), con la misma cota de 32 pasos simulados y sin la corrección hipotética del programa de palíndromos.

## Resultado

| Estado del par | Cantidad | Código en el TSV |
| --- | ---: | --- |
| Termina, fila sin ejecutar | 4 147 | `inactive` |
| Termina, fila activada y diferencia en alguna vista | 1 807 | `detected` |
| Termina, fila activada sin diferencia en las vistas | 12 | `active_undetected` |
| Corte, fila sin ejecutar en el recorrido observado | 270 | `cut_inactive` |
| Corte, fila activada con diferencia en el prefijo común | 564 | `cut_prefix_diff` |
| Corte, fila activada sin diferencia en el prefijo común | 6 | `cut_active` |

Los 82 mutantes modifican 44 transiciones distintas. La batería cubrió 29 de ellas y activó 50 mutantes. En los 2 389 pares activados se verificó un cambio físico inmediato. Todos los desacuerdos de las vistas, incluso los de prefijos censurados, tuvieron activación e infección previas.

De los 35 mutantes sin detección en pares terminados, 32 no llegaron a activarse y dos (`read_1B_BACK` y `read_XB_BACK`) se activaron exclusivamente en pares censurados. Ambos presentaron diferencias de prefijo. De los 48 con alguna activación en pares terminados, 47 tuvieron al menos una detección. El restante, `read_0B_BACK`, produjo los 12 pares activados sin diferencias y los seis cortes activados sin diferencias del prefijo. Los 18 proceden de concatenación. La misma variante también mostró 31 prefijos divergentes en otras entradas con corte. Estos datos impiden inferir equivalencia a partir de los 12 pares terminados.

Entre los 1 819 pares activados y terminados hubo 1 003 diferencias de veredicto, 1 777 de configuración terminal sin historial, 1 787 de registro terminal completo y 1 807 al incluir todas las vistas. Son recuentos condicionados a cobertura y terminación. La selección puede depender del fallo. Se mantienen los denominadores del estudio principal y se excluyen los 840 cortes de toda comparación terminal.

## Método y límites

1. [check.py](check.py) regenera cada mutante, comprueba las huellas del JAR, del modelo, de los 82 XML y de las 83 entradas, y localiza la única transición modificada en cada XML. Verifica que las guardas permanecen intactas y que las filas de un mismo estado del modelo limpio no se solapan.
2. [Coverage.java](Coverage.java) ejecuta el modelo limpio en JFLAP 7.1 una vez por entrada. Antes de cada micropaso identifica la fila por estado de control y cuatro lecturas. En [guards.tsv](guards.tsv), `_` representa el blanco de JFLAP, `~` el comodín y `B` un símbolo literal. Varias variantes pueden cambiar una misma fila. Se contrastan el total de micropasos y la fase de cierre de cada entrada con [baseline.tsv](../results/baseline.tsv).
3. En la primera activación de cada par, se copian las cuatro cintas y sus cabezales antes de avanzar porque JFLAP modifica las cintas durante el paso. En el XML mutado se ejecuta un micropaso desde el mismo estado de control y esas copias. La primera llegada es común a ambas ejecuciones por determinismo y por haber cambiado una sola fila. El recuento de visitas posteriores sigue exclusivamente el recorrido limpio.
4. La infección inmediata se mide comparando los dos sucesores físicos. En [coverage.tsv](coverage.tsv), `hits` cuenta activaciones, `first_micro` numera desde uno la primera transición activada y vale cero si no se visitó. En `delta`, `q` indica un cambio del estado interno, `Ti` del contenido físico de la cinta i y `Hi` del índice de su cabezal. Una extensión de blancos también puede alterar la representación física. El campo vacío indica ausencia de diferencia medida o de visita. La detección, en cambio, exige diferencias en las vistas lógicas publicadas. No se presupone que los cambios físicos persistan.

## Reproducción

Desde la raíz del repositorio, con Python 3.12, JDK 21 y la misma copia de JFLAP 7.1 del [estudio](../README.md), ejecute lo siguiente.

```powershell
python -B -m replication.coverage.check --jar 'ruta/al/JFLAP7.1.jar' --verify
```

El comando reutiliza los adaptadores de programas y compila Java en un directorio temporal. Verifica las dos tablas y el [resumen por operador](summary.json). Omitir `--verify` regenera los tres archivos en esta carpeta.
