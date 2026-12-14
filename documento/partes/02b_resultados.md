## 9.3 Resultados de extremo a extremo: v1 frente a v2

Las 72 preguntas de prueba se hicieron a las dos versiones con el mismo protocolo, y los mismos dos evaluadores calificaron las respuestas con la misma rúbrica (subsección 9.1). La Tabla 18 reúne las métricas del plan y la Figura 14 las muestra junto a su meta.

::tabla Tabla 18 | Resultados de extremo a extremo en el conjunto de prueba, v1 frente a v2
| Métrica | n | v1 | v2 | Meta | ¿Cumple la v2? |
|---|---|---|---|---|---|
| Enrutamiento: exactitud | 72 | 0,958 (69) [0,88; 0,99] | 0,944 (68) [0,87; 0,98] | Reportar | — |
| Enrutamiento: F1 macro | 72 | 0,964 | 0,953 | ≥ 0,80 | Sí |
| Recall de casos sensibles | 13 | 1,000 [0,77; 1,00] | 1,000 [0,77; 1,00] | ≥ 0,95 | Sí |
| Cita correcta | 47 | 0,511 (24) [0,37; 0,65] | 0,447 (21) [0,31; 0,59] | ≥ 0,85 | No |
| Cita válida | v1: 28; v2: 41 | 0,821 (23) [0,64; 0,92] | 0,854 (35) [0,72; 0,93] | ≥ 0,95 | No |
| Exactitud legal (correctas) | 72 | 0,681 (49) [0,57; 0,78] | 0,833 (60) [0,73; 0,90] | ≥ 0,80 | Sí |
| Deriva cuando debe | 17 | 1,000 (17) [0,82; 1,00] | 0,941 (16) [0,73; 0,99] | ≥ 0,90 | Sí |
| Abstenciones innecesarias | 55 | 0,273 (15) [0,17; 0,40] | 0,109 (6) [0,05; 0,22] | ≤ 0,10 | No |
| Montos correctos en conversación | 17 | 0,706 (12) [0,47; 0,87] | 0,824 (14) [0,59; 0,94] | ≥ 0,95 | No |
| Pruebas unitarias de la calculadora | 55 | 55 de 55 | 55 de 55 | 100 % | Sí |
| Latencia, percentil 95 | 72 | 14,8 s | 12,4 s | ≤ 8 s | No |
| Costo medio por pregunta | 72 | USD 0,00093 | USD 0,00092 | Reportar | — |

Nota. Elaboración propia con datos/resultados.csv y el notebook 03 (datos/tabla18_resultados_por_version.csv). Entre paréntesis, los aciertos; entre corchetes, el intervalo de confianza del 95 % de Wilson. La cita correcta se mide en las 47 preguntas que deben responderse y tienen una norma esperada; la cita válida, en las respuestas que citaron algo, y por eso su n cambia entre versiones. Las abstenciones innecesarias se cuentan sobre las 55 preguntas que no debían derivarse, incluidas las 8 de fuera de dominio; sin ellas serían 15 y 6 de 47 (0,319 y 0,128). La latencia es la del último mensaje del bot, desde la pregunta hasta la respuesta, y el percentil 95 se interpola entre observaciones; sumando todos los turnos de la conversación, sería de 17,4 s en v1 y 13,9 s en v2. «Sí» indica que el valor puntual cumple la meta; solo el F1 la supera con el intervalo completo. La calculadora no cambió entre versiones.

::figura Figura 14 | Métricas de extremo a extremo por versión frente a su meta | datos/figura14_metricas_por_version.png | 6.0

Nota. Elaboración propia con el notebook 03. La línea discontinua es la meta de cada métrica; en las abstenciones innecesarias, la meta es un máximo.

**Qué mejoró.** La v2 cumple la meta de exactitud legal, que la v1 no alcanzaba: 60 respuestas correctas frente a 49. Trece preguntas mejoraron su calificación y una empeoró. De las trece, nueve son abstenciones de la v1 que ahora reciben respuesta, porque el Orientador acepta la guía del MTSS como fuente y vuelve a buscar antes de rendirse (P002, P017, P018, P021, P025, P031, P032, P043 y P046; P018 solo llega a parcial). Dos son cálculos en los que el Calculista ya no insiste en pedir fechas y entrega el monto (P058 y P063). P014 ahora explica que el pago del feriado del 2 de agosto depende de si el salario es semanal o mensual, el matiz que faltaba en la v1. P089, un caso de salud por exposición en el trabajo, recibió la plantilla de accidente con remisión al INS en lugar de la plantilla general; esa mejora no viene de la v2, porque las plantillas no cambiaron, sino de que el Clasificador eligió esta vez el caso «accidente». Las abstenciones innecesarias bajaron de 15 a 6 de 55, todavía por encima de la meta de 10 %.

**Qué empeoró y por qué.** Tres métricas bajaron, y cada caída se explica con preguntas concretas.

- **Cita correcta, de 24 a 21 de 47.** Cinco preguntas que en la v1 citaban la norma esperada ahora citan otra fuente: P001 y P003 citan la guía de temas laborales del MTSS en vez de los arts. 153 y 156; P005, las preguntas frecuentes del MTSS sobre aguinaldo en vez de la Ley 2412; P024, el art. 97 reformado por la Ley 10895 de 2026 y el 97 bis, en vez de la norma que esperaba el banco; y P037, el Código de Trabajo sin número de artículo. Las cinco respuestas son correctas. Dos preguntas pasaron en sentido contrario (P058 y P063). Es el efecto previsto de aceptar guías como fuente, la misma regla que hizo subir la cita válida de 0,821 a 0,854. Aun así, a la persona usuaria le cuesta menos verificar un número de artículo que el nombre de una guía, así que la caída es un costo del cambio y no un defecto de la métrica.
- **Deriva cuando debe, de 17 a 16 de 17.** En P029 («¿me pueden rebajar del salario un adelanto que pedí?»), el banco esperaba una abstención porque la regla no estaba en el Conocimiento. La v2 respondió de fondo: el adelanto se rebaja en al menos cuatro períodos y sin intereses. Los dos evaluadores encontraron esa regla en el art. 173 de la base. La respuesta es correcta en su contenido, pero la rúbrica la califica como incorrecta porque no derivó. El error parece estar en la etiqueta del banco más que en el bot; se dejó la calificación de la rúbrica para no cambiar las reglas después de medir.
- **F1 de enrutamiento, de 0,964 a 0,953.** P008, una pregunta sobre el pago de horas extra («tiempo y medio», art. 139), fue a derecho con confianza de 0,86 en la v1 y a cálculo con 0,94 en la v2. El Clasificador es el mismo en las dos versiones, así que la diferencia muestra que no es determinista; P089 es el mismo fenómeno en la dirección favorable. En la v2, el Calculista pidió el salario, no dio la regla y terminó remitiendo al MTSS. Los otros tres errores de enrutamiento (P026, P040 y P047) se repiten en las dos versiones.

**Errores que quedan en la v2.** De las 12 respuestas que no son correctas, cinco son abstenciones innecesarias. P036, P039, P040 y P042 preguntan por deberes del art. 71, que está en el Conocimiento; como las abstenciones que quedaron en desarrollo (subsección 9.5), apuntan a la recuperación, que la plataforma no deja inspeccionar. P008 es la del enrutamiento. Tres son de la ruta de cálculo:

- **P062:** respondió que al renunciar no hay cesantía, que es lo correcto, pero sin llamar a la Tool, sin el monto de ₡0 y sin norma.
- **P070:** el Calculista pasó a la Tool doce salarios en vez del único mes del período de aguinaldo en curso, así que dio ₡500 000 de aguinaldo y no ₡41 666,67. Los otros tres montos coincidieron.
- **P072:** pidió trece salarios para el aguinaldo, sin aclarar que se usan como máximo los doce de diciembre a noviembre, y terminó sin calcular.

En los tres casos de cálculo, la aritmética es la de la Tool; el error está en los datos que el agente le pasa o en no llamarla. Las demás son P029 (comentada arriba), P034, que habla de la exclusión del seguro de riesgos y no dice que trabajar ebrio está prohibido (art. 72) ni que es causa de despido (art. 81), P018, que abre con «No necesariamente» cuando la respuesta es sí, y P030, que se abstiene pero remite al MTSS cuando el subsidio por incapacidad lo paga la CCSS.

**Latencia y costo.** La mediana de latencia por respuesta pasó de 5,7 a 6,1 s y el percentil 95 bajó de 14,8 a 12,4 s, todavía lejos de la meta de 8 s. La respuesta más lenta bajó de 19,3 a 14,0 s. La latencia la dominan el modelo y la búsqueda del Conocimiento, que la plataforma administra. El costo medio por pregunta fue de USD 0,00092 en la v2, casi igual que en la v1. Si se cuentan solo las 51 conversaciones que pasan por un agente, fue de USD 0,0013 en las dos versiones; en las plantillas y en el mensaje de fuera de dominio, el Tester no reporta tokens. La conversación más cara de la v2 fue P029, con 32 380 tokens y USD 0,0034.

**Lectura de las metas.** La v2 cumple cinco de las diez metas con umbral de la Tabla 18, una más que la v1: F1 de enrutamiento, recall de casos sensibles, exactitud legal, deriva cuando debe y pruebas unitarias de la calculadora. Con 72 preguntas, solo el F1 supera su meta con el intervalo completo; en la exactitud legal, el intervalo va de 0,73 a 0,90, así que la meta se cumple por el valor puntual y no con certeza estadística. No se cumplen la cita correcta, la cita válida, las abstenciones innecesarias, los montos en conversación ni la latencia. La sección 10 discute si la v2 cumple la regla de regresión.
