# Por qué el cambio de destino reconoce palíndromos binarios

[Archivo publicado, líneas 8 a 45](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/machines/palindrome2.txt#L8-L45) · [Resultados acotados](README.md) · [Control en JFLAP](../replication/README.md)

**Proposición.** Con la cabeza inicialmente sobre el primer símbolo de una palabra binaria finita, blancos a ambos lados y las reglas de prioridad descritas en el [intérprete directo](palindrome.py), cambiar únicamente el destino de la regla de la línea 37 de `5i` a `4i` produce una máquina que siempre se detiene y acepta exactamente los palíndromos. Para la palabra vacía la cabeza comienza sobre un blanco.

**Invariante.** Al entrar en el estado 0 o en el 3 quedan sin borrar exactamente los símbolos de un intervalo contiguo, posiblemente vacío. Su palabra es u. La entrada original tiene la forma v u rev(v) para alguna v. Si el intervalo contiene símbolos, el cabezal señala su extremo izquierdo en el estado 0 y el derecho en el 3. Si se ha agotado, señala un blanco. Al inicio v es vacía y u es la entrada.

En cualquiera de los dos estados, si u es vacía se acepta. Para una u no vacía se borra el símbolo a del extremo señalado. La máquina recuerda a mediante el sufijo o para 0 o i para 1. Desde 0 busca hacia la derecha mediante la familia 1 y desde 3 busca hacia la izquierda mediante la familia 4. Cada búsqueda atraviesa símbolos no blancos hasta el primer blanco y vuelve una celda hacia el interior. Esto requiere que la lectura no blanca en 4i mantenga la fase 4i. En la tabla publicada, esa lectura pasa directamente a 5i y puede comparar antes de alcanzar el extremo correcto.

Si u tenía un solo símbolo, al volver se lee la celda recién borrada y se acepta. Si tenía al menos dos, los estados 2 o 5 comparan a con el símbolo del extremo opuesto. Si difieren, la entrada no es palíndroma y se rechaza. Si coinciden, escribimos u = a y a, donde y puede ser vacía. Se borra el extremo opuesto y se avanza una celda hacia el interior. El control pasa a 3 o a 0 respectivamente, ahora con v ampliada por a y con y como intervalo residual. Se restablece el invariante.

Toda búsqueda es finita. Cada retorno a 0 o 3 reduce en dos la longitud residual, y las salidas por vacío, símbolo central o diferencia son terminales. Por inducción sobre la longitud restante, la máquina termina con el veredicto especificado.

**Alcance.** Este es un argumento matemático sobre la variante y su semántica declarada. Las comprobaciones para 511 entradas por versión son evidencia experimental adicional. Esta proposición no se ha mecanizado en Lean y no atribuye un defecto al simulador de Morphett ni al motor de JFLAP.
