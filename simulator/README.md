# Simulador local de la MTU de cuatro cintas

**Versión portátil.** Descarga y abre [MTU.html](MTU.html) para usar el simulador como un único archivo. Se genera con `python simulator/portable.py`. La opción `--check` verifica que coincide con las fuentes. Para ejecutar la prueba de navegador de esa versión, fija `$env:MTU_FILE="MTU.html"`.

Abre [index.html](index.html) con doble clic. Conserva en la misma carpeta `index.html`, `screen.css`, `model.js`, `engine.js` y `app.js`. Basta un navegador moderno con JavaScript. El programa funciona sin conexión, sin servidor y sin instalar JFLAP. El editor conserva los cambios en memoria hasta recargar la página.

## Dos programas para la misma palabra

Selecciona **III-225 · 0101** y avanza dos veces con **Regla**. El programa acepta en 90 micropasos. Aún queda `01` por leer. Selecciona **Prueba de blanco · 0101** y avanza hasta el final. El programa comprueba el símbolo que sigue al primer uno. Encuentra un cero y rechaza en 173 micropasos. Prueba **Prueba de blanco · 0001** como control positivo. Acepta tras cinco reglas y 283 micropasos. El intérprete de cuatro cintas se mantiene fijo en los tres ejemplos.

## Actividad de clase

1. Comienza en **III-225 · 0101**. La primera frontera READY aparece en el micropaso 17. Pulsa **Inicio** para ver la carga desde INIT y **Reiniciar** para regresar al 17. El botón **Micropaso** ejecuta una transición del control. **Regla** avanza a la siguiente frontera observable. El botón de la izquierda retrocede en la escala correspondiente.
2. Avanza dos veces con **Regla**. La máquina pasa de q1 a q2 y luego a q3. Acepta en el micropaso 90 con traza RR. Observa que quedan símbolos sin leer.
3. Cambia a **III-225 · 0000**. Compara las dos últimas filas de la tabla. En el micropaso 211, C2 lee blanco. En el 250, REJECT confirma que falta una regla. Las dos filas tienen cuatro pasos y traza RRRR.
4. En **Recuperación · S**, comprueba que C2 pasa de 0 a 1 y regresa a 0 sin mover su cabezal. El ejemplo **Escritura a la izquierda · L**, creado para esta interfaz, muestra una escritura en la posición −1 partiendo de X.
5. Descarga el TSV para analizar todas las fronteras calculadas, incluso las posteriores a la posición visible. Cada fila incluye identificador, paso, fase de control, estado binario, posición de C2, celdas no blancas, movimientos y micropaso. El identificador local distingue los ejemplos y la palabra. Para reproducir un programa propio, guarda también su JSON.

## Qué se simula

[build.py](build.py) lee [mtu.jff](../model/mtu.jff), [slide225.json](../examples/slide225.json) y [recovery.json](../examples/recovery.json). Guarda la tabla de 100 transiciones y los dos programas en [model.js](model.js). [engine.js](engine.js) interpreta la tabla en cuatro cintas dispersas. En lectura, `~` coincide con cualquier símbolo. En escritura, conserva la celda. Un elemento XML vacío representa el blanco. La etiqueta δ enumera las transiciones desde 1 en el orden del XML.

El navegador calcula los micropasos al cargar la palabra. Cada instantánea conserva la fase, las cuatro cintas y sus cabezales. Se muestra una ventana alrededor de cada cabezal. El origen de C2 se fija en la primera posición de datos, por lo que la marca temporal m comienza en −1. C1 conserva el programa. C3 contiene el estado binario y C4 registra movimientos. Durante UPDATE el código de C3 puede estar parcialmente reescrito. El panel lateral conserva el estado de la última frontera y resalta la regla aplicable en READY o el registro bajo examen durante la búsqueda. Véase el [contrato de codificación](../docs/diseno.md).

**Editar JSON** admite una máquina determinista de una cinta con los campos `states`, `start`, `finals` y `rules`. Cada regla contiene origen, lectura, escritura, movimiento y destino, en ese orden. Se validan estados, finales, símbolos, movimientos, unicidad por origen y lectura, y ausencia de salidas desde finales. Se admite la palabra vacía. En la entrada se permiten 0, 1 y X. En el programa B indica blanco. Los movimientos L, R y S corresponden a izquierda, derecha y permanencia.

Los límites de la interfaz son 32 estados con nombres de hasta 18 caracteres, 48 símbolos de entrada, 64 reglas aplicadas y 100 000 micropasos por ejecución. Alcanzar un límite de ejecución deja el resultado abierto. El simulador implementa el alfabeto físico del modelo. La extensión por bloques queda fuera de la interfaz.

## Pruebas reproducibles

Desde la raíz del repositorio, con Python 3.12 y Node.js 20, ejecuta

```sh
python simulator/build.py --check
node simulator/test.cjs
```

La primera orden compara la tabla distribuida y los ejemplos con sus fuentes actuales. Para regenerar la tabla tras cambiar las fuentes, ejecuta `python simulator/build.py` y repite ambas pruebas. La segunda orden compara las **2 491 observaciones de 759 entradas** de [baseline.tsv](../results/baseline.tsv) usando el límite experimental de 20 pasos. Verifica también la recuperación, los errores de entrada y la detención por límite. La comparación cubre las fronteras registradas, no cada configuración intermedia de JFLAP.

La prueba opcional de interfaz requiere Playwright y Chromium. Ejecuta `node simulator/test-browser.cjs`. Si usas Chrome instalado, define antes `$env:MTU_BROWSER="chrome"` en PowerShell. La prueba abre el archivo local con la red desactivada, recorre los cuatro ejemplos, valida la descarga TSV y el editor, y comprueba el ancho de página en varias resoluciones.
