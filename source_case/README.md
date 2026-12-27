# Exploración posterior de un programa de palíndromos

En el [programa publicado en el repositorio de Anthony Morphett](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/machines/palindrome2.txt#L1-L7), el comentario inicial describe un reconocedor de palíndromos binarios. Esta revisión contrasta ese objetivo con el comportamiento de las 26 reglas publicadas. Es un análisis exploratorio posterior a la observación de discrepancias. Se mantiene separado de la evaluación del detector.

**Resultado.** En las 511 palabras binarias de longitud 0 a 8 se encontraron 62 discrepancias con la propiedad de palíndromo. Los ejemplos más cortos fueron `0010` y `1011`, ambos aceptados indebidamente. Las palabras `010010` y `110011` son los rechazos incorrectos de menor longitud. Al cambiar en memoria un solo destino de transición, las 511 palabras coincidieron con la propiedad. Esta comprobación acotada no establece corrección para cualquier longitud.

| Versión | Verdaderos positivos | Verdaderos negativos | Falsos positivos | Falsos negativos | Cortes | Atascos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Publicada | 51 | 398 | 52 | 10 | 0 | 0 |
| Hipótesis local | 61 | 450 | 0 | 0 | 0 | 0 |

## Cómo aparece la diferencia

La [línea 37 del archivo original](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/machines/palindrome2.txt#L33-L37), numerada desde uno, mueve la cabeza a la izquierda y cambia de `4i` a `5i` en la rama comodín. La hipótesis local conserva `4i` en esa rama. La regla específica para el blanco en la línea 36 permanece intacta y lleva a `5i` desplazándose a la derecha.

En `0010`, al terminar el séptimo paso queda un cero en la posición 1. La versión publicada aplica la línea 37 y llega a `5i` en la posición 0, ya vacía. La siguiente lectura del blanco causa aceptación en el paso 9. Bajo la hipótesis, el mismo blanco se lee en `4i`, la cabeza vuelve a la posición 1 y `5i` compara el cero pendiente. Se rechaza al paso 10. Las [trazas medidas](results/traces.tsv) muestran las dos trayectorias para ambos contraejemplos mínimos.

En cada versión 132 palabras aplicaron la regla investigada y el máximo observado fue de 29 pasos. Alcanzar la línea por sí solo no implica que cambie el resultado. Las discrepancias por longitud fueron 2 en longitud 4, 8 en 6, 16 en 7 y 36 en 8.

## Independencia y alcance

El [intérprete directo](palindrome.py) es una implementación independiente en Python del subconjunto determinista usado en el archivo. Lee los cinco campos sin expandir ni convertir las reglas a JFLAP. No importa los adaptadores, máquinas, intérpretes universales ni resultados del proyecto. No ejecuta JavaScript del repositorio externo. La prioridad de coincidencia se comprobó contra [GetNextInstructions](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/jsturing.js#L398-L419) y la [descripción de la sintaxis](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/turing.html#L176-L195).

Se inicia en el estado 0 con la cabeza en la posición 0 de una cinta bidireccional. El blanco es `_`. Los comodines se resuelven dando prioridad al estado y al símbolo exactos. El asterisco en escritura o destino conserva el valor y en movimiento mantiene la posición. Solo `halt-accept` y `halt-reject` producen veredictos. Otra parada, la falta de una regla y agotar el límite de 512 pasos se registran por separado. La condición esperada se calcula comparando cada palabra con su reversa.

La diferencia se reproduce al interpretar el propio programa. Esto permite distinguir el comportamiento de esa tabla de un error en una traducción o un simulador universal. El análisis no atribuye el fallo al simulador web ni evalúa versiones distintas del archivo.

## Reproducción

Desde la raíz del repositorio con Python 3.12

```powershell
python -B source_case/palindrome.py --verify
python -B -m unittest -v source_case.test_palindrome
```

La primera orden descarga exclusivamente los bytes de `palindrome2.txt` de la revisión fijada, verifica su SHA-256 `48f453b30ff8c64ac8225237f4996e02df53e1643a6d2a4eed80ebef4048a509` y contrasta los tres resultados byte por byte. Puede usarse `--source ruta/al/palindrome2.txt` para proporcionar una copia local exacta. Para escribir otra corrida sustituir `--verify` por `--out ../replica-palindromo`. El repositorio no redistribuye la tabla original ni la hipotética.

En [cases.tsv](results/cases.tsv), `lambda` designa la entrada vacía. Importar `word` como texto para mantener los ceros iniciales. El [resumen](results/summary.json) desglosa las clasificaciones por longitud y versión.
