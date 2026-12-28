# Segunda revisión SIMULADA del manuscrito integrado

**Recomendación simulada · Revisión menor del contenido científico**

Evaluación interna del primer borrador de *Beyond output equivalence* para el público de *Information and Software Technology*. Comprende [introducción y método](../manuscript/main.tex), [estudio y discusión](../manuscript/study.tex) y [referencias](../manuscript/references.tex). La revista no intervino en este ejercicio. La recomendación expresa una valoración del texto y carece de carácter editorial.

## Qué cambió desde la primera revisión

Las objeciones principales del [primer dictamen](referee-methods.md) quedaron atendidas. Las secciones 3.4 y 4.3 separan el historial, la inicialización y las observaciones interiores. Los incrementos atribuibles a estas últimas son 8 de 5.966, 10 de 9.427 y 0 de 1.253. La tabla 4 identifica el único programa de la ampliación que aporta esos diez casos. Las secciones 4.4 y 6.2 explican el efecto de las exclusiones, en particular la escasa proporción evaluable del intérprete unario.

El contraste de los dos órdenes de concatenación fortalece el argumento de la sección 5.3. El ahorro por selección baja de 56 a 28 transiciones y las vistas siguen coincidiendo. Los controles de escritura demuestran por qué ese valor tampoco certifica la cinta. La sección 5.4 distingue el coste de validar vistas del coste de mantener el historial. La dispersión de los tiempos justifica evitar una recomendación de velocidad.

## Prioridades antes del envío

1. **Precisar el comparador y la cota en la sección 3.4.** Los scripts [del prototipo](../replication/study_external.py) y [del intérprete unario](../architecture/study.py) cotejan cada variante con la traza directa de la fuente, después de comprobar la concordancia del modelo limpio. Explicitar esa secuencia. La cota de 32 pasos y 100.000 transiciones internas corresponde al análisis principal de mutaciones. El piloto y la comparación limpia tienen límites propios.
2. **Acotar el resultado del resumen.** La igualdad de variantes detectadas corresponde al registro terminal con historial frente a todas las vistas en pares evaluables. En el catálogo, pasar del veredicto a la configuración final eleva las variantes detectadas de 39 a 47. Considerar prefijos excluidos vuelve a cambiar el conjunto. El resumen debe especificar qué dos observadores compara.
3. **Concretar la transferencia a otros intérpretes.** En la sección 6.1 bastaría un ejemplo breve de qué conservaría un depurador al reproducir una discrepancia y qué debe registrar para reconstruir la posición. Los testigos hasta el paso cuatro sustentan una hipótesis para programas más largos. No exigen otra batería para defender el alcance actual.
4. **Cerrar la presentación y la reproducibilidad.** Las 24 claves bibliográficas tienen entrada y las 24 entradas se citan. Añadir llamadas explícitas en el texto a todas las tablas y figuras. Antes del envío, completar el acceso al archivo de datos, la revisión humana y las declaraciones de autoría, financiación, intereses y uso de IA previstas en la [guía de la revista](https://www.sciencedirect.com/journal/information-and-software-technology/publish/guide-for-authors).

**Conclusión.** Los recuentos del borrador concuerdan con la [auditoría](../manuscript/audit.json) y las tablas examinadas en la primera ronda. El aporte defendible es mostrar cuándo un equipo encuentra más ejecuciones afectadas aunque siga detectando las mismas variantes. Los pendientes de depósito y validación de autoría impiden considerar esta versión lista para envío.
