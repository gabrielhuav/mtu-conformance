# Familia infinita de aceptaciones indebidas en el ejemplo 2

**Proposición.** Para cada entero n ≥ 1, con las tres reglas y la codificación del ejemplo 2 de Copstein y Melo, la tabla histórica de cuatro cintas alcanza su estado final 20 sobre la entrada codificada de 0ⁿ. La máquina ordinaria de III-225 con q₃ final se detiene en q₂ tras n reglas y el lenguaje anunciado 0⁺1 excluye la palabra. La discrepancia con ambos criterios persiste para toda longitud positiva de una cadena de ceros.

La proposición se refiere al XML fijado en [check.py](check.py), con cada bloque vacío interpretado como estado, cintas bilaterales ilimitadas, blanco inicial, primera cabeza sobre el primer bit y otras cintas vacías. La lectura `~` es comodín y la escritura `~` conserva el símbolo. El movimiento S es interno al intérprete. La tabla simulada solo usa R. El diagnóstico de la salida por la derecha ya figura en la revisión de Rico Espluga, §3 E2, citada en la [auditoría](../curso.md). Aquí se deriva una familia de testigos y su coste exacto para una única tabla. No se afirma primicia.

## Invariante e inducción

Escribamos Dₙ = 0(10)ⁿ⁻¹ para la palabra codificada. El prefijo P de 45 bits incluye las tres reglas y el separador triple. Los números de control siguientes son identificadores del XML, con independencia de los nombres repetidos.

Tras procesar i ceros, con 0 ≤ i < n, se alcanza el control 7 en estas condiciones.

- T1 conserva P Dₙ con cabeza en su primera celda. Esta condición distingue la entrada a una vuelta de otras visitas al control 7.
- La región no blanca de T2 es exactamente Dₙ, con cabeza en el cero de índice 2i desde el comienzo actual de la región. Su origen físico puede haber cambiado.
- Para i = 0, T3 solo contiene un cero y la cabeza lo señala. Para i > 0 señala el primero de dos ceros consecutivos, con blanco inmediatamente a la izquierda y blancos a partir del extremo derecho del par. A la izquierda de ese blanco puede haber residuos. No se supone que T3 se haya borrado por completo.
- T4 está vacía. Su posición absoluta es irrelevante.

**Base.** Los controles 0, 1 y 3 recorren P, el 4 copia Dₙ en T2 y el 2 rebobina ambas cintas. Los controles 5 y 6 preparan el primer campo de T3 y dejan el control en 7. El bloque `initialize` del [certificado](zeros.py) verifica esta fase con v = n − 1.

**Paso.** Si i = 0, el campo activo selecciona la primera regla. Si i > 0, se descarta la primera por diferencia de estado y se selecciona la segunda. Ambas leen y reescriben 0, pasan a q₂ y mueven a la derecha. La tercera regla no se alcanza en esta familia. El intérprete marca los bordes del símbolo, copia la región mediante T4 y la reconstruye en T2. Los controles 31 y 32 renuevan el campo de q₂. El comprobador contrasta que al llegar a 18 la región de T2 y la posición relativa del cursor son las de entrada y que T4 está vacía.

En 18 se recorre el cero. Si hay otro símbolo, se lee el separador 1 y se avanza hasta el siguiente cero. La búsqueda vuelve al principio de P y el reajuste de T3 queda acotado por el blanco a la izquierda del nuevo campo. Se restablece el invariante para i + 1. Si era el último símbolo, T2 muestra el blanco. La transición 18 → 20 lo reconoce sin consultar el estado simulado y acepta. Cada vuelta consume un cero más. Los recorridos internos terminan porque recorren segmentos finitos.

En M, la primera regla lleva a q₂ y la segunda se aplica n − 1 veces. Desde q₂ no existe regla para blanco y q₂ no es final. Esto prueba las dos discrepancias.

## Coste de la ejecución histórica

En cada vuelta se distinguen las ramas primera o posterior y última o no última. Cuando hay ceros previos, p = i − 1. Cuando hay un cero siguiente, r = n − i − 2. Las variables presentes en cada fila son no negativas, incluido el caso de cero repeticiones.

| Fase | Transiciones certificadas | Expresión en n e i |
|---|---:|---:|
| Inicialización | 97 + 6v | 6n + 91 |
| Única vuelta si n = 1 | 31 | 31 |
| Primera si n ≥ 2 | 54 + 8r | 8n + 38 |
| Interior, 1 ≤ i ≤ n − 2 | 95 + 12p + 8r | 8n + 4i + 67 |
| Última si n ≥ 2 | 58 + 12p | 12n + 34 |

Para n = 1 hay **128** transiciones. Para n ≥ 2 la suma es

```text
(6n + 91) + (8n + 38) + (n − 2)(8n + 67) + 2(n − 2)(n − 1) + (12n + 34)
= 10n² + 71n + 33.
```

En particular, n = 4 da 477 transiciones, como en la lámina. Los [registros de JFLAP 7.1](cases.tsv) contienen los ocho primeros casos. La fórmula cuenta transiciones físicas del intérprete bajo las condiciones anteriores.

## Qué comprueba el código

```powershell
python -B research-audit/course/zeros.py
```

La ejecución desde la raíz usa Python 3.12 y comprueba la huella del XML público en memoria. Con `--original ../external/original.jff` se puede trabajar sin red. No se distribuye el XML. Los números de regla de `zeros.py` son ordinales de transición del XML, desde uno. Los identificadores de estado conservan la numeración original.

El verificador representa cada cinta mediante dos secuencias orientadas desde el cursor. Los fragmentos repetidos se mantienen como pares de una palabra y un exponente libre. Para un bucle se verifican la vuelta al control inicial, la dirección uniforme por cinta, los símbolos leídos y el bloque escrito en cada repetición. Las cintas inmóviles conservan el dato. El bucle puede entonces consumir un bloque completo de potencia k y apilar su escritura en orden inverso, por inducción en k. Para desplazar un símbolo explícito alrededor de una repetición se usa (ab)ᵏa = a(ba)ᵏ. Un segmento opaco nunca se puede leer. El programa verifica además que los guardas de transiciones con origen común son disjuntos.

Se comprueban simbólicamente la base y las cuatro ramas del paso. Por separado, el ejecutor concreto de XML cuenta cada transición para n de 1 a 28. La demostración combina la inducción escrita con comprobaciones simbólicas en Python. La interpretación de bloques, la fidelidad del propio comprobador y su correspondencia con el motor Java siguen siendo supuestos a revisar. No es una prueba mecanizada del motor de JFLAP.
