## 9.5 Análisis de errores y optimización

Cada falla se clasificó en una de cinco causas: enrutamiento (la intención o el tipo de caso fue otro), recuperación (la búsqueda no trajo la fuente), generación (la trajo y el agente respondió mal o se abstuvo), cálculo (la Tool dio otro monto) o datos (la fuente faltaba o estaba mal segmentada). En la v1, las 23 respuestas que no fueron correctas se reparten así:

- **Abstención con respaldo en la base (14).** El Orientador respondió «No tengo información suficiente» aunque el Conocimiento tenía la respuesta: un artículo del Código (por ejemplo, el art. 28 para el preaviso) o una guía del MTSS o la CCSS. La causa principal fue una regla de las instrucciones: solo aceptaba fragmentos con encabezado de artículo, así que descartaba las guías institucionales, que no tienen número de artículo. Es una falla de generación inducida por las instrucciones; en algunos casos se suma la recuperación.
- **Diálogo del Calculista (5).** En cuatro preguntas no llegó a dar un monto: insistía en pedir la fecha de ingreso cuando la persona solo sabía la duración, pedía otra vez el motivo de salida o aceptaba la premisa equivocada de «13 salarios» para el aguinaldo. En la quinta, una liquidación completa, calculó solo el preaviso. Ningún monto entregado fue incorrecto.
- **Cambio de ruta innecesario (1).** Ante la pregunta por la tarifa de las horas extra, sin datos, el Orientador pasó al Calculista con «Con gusto lo calculamos» en vez de explicar la regla.
- **Respuesta incompleta (1).** Sobre el pago del 2 de agosto, respondió «no» y solo explicó el caso del pago semanal; omitió que con pago quincenal o mensual el feriado ya viene incluido en el salario.
- **Derivación a otra institución (2).** Una exposición a agroquímicos se derivó con la plantilla general al MTSS y no con la de accidente y enfermedad laboral, que remite al INS; y una consulta sobre el subsidio por incapacidad se remitió al MTSS y no a la CCSS, que lo paga.

Ninguna falla se debió a la calculadora ni a artículos mal segmentados. El Clasificador se equivocó de intención en 3 preguntas, pero en dos la respuesta igual fue correcta y la tercera terminó en una abstención que también habría ocurrido por la otra ruta. Por eso la v2 cambió las instrucciones de los agentes y no el Clasificador, el Conocimiento ni la Tool.

**Desviación del plan.** El Avance 2 preveía diagnosticar solo con el conjunto de desarrollo y usar el de prueba una vez por versión. En la práctica, la v1 se corrió primero en prueba y después en desarrollo, y los tipos de error de la tabla anterior se identificaron con los dos conjuntos. Para limitar el sesgo, los cambios de la v2 son reglas generales que no mencionan ninguna pregunta del banco, y su efecto se comprobó primero con el conjunto de desarrollo, antes de correr la v2 en prueba. Aun así, la mejora de la v2 en prueba puede estar sobreestimada, porque el diagnóstico vio esas preguntas (sección 13).

La Tabla 20 registra los cambios aplicados y su efecto en el conjunto de desarrollo o en los 28 mensajes de ataque. Las tres filas que el Avance 2 había dejado como candidatas y no se aplicaron se retiraron: palabras coloquiales en el Conocimiento, ajuste del umbral de confianza y regla de respaldo para casos sensibles. El Clasificador no tuvo errores de casos sensibles que las justificaran.

::tabla Tabla 20 | Iteraciones de optimización de v1 a v2
| Cambio aplicado | Métrica afectada | Antes (v1) | Después (v2) |
|---|---|---|---|
| Orientador: acepta guías del MTSS, la CCSS y el INS como fuente, comprueba que el fragmento contenga la regla, vuelve a buscar antes de abstenerse y explica la regla sin cambiar de ruta cuando no hay datos para calcular | Abstenciones innecesarias (desarrollo, 24 preguntas con respuesta) | 6 de 24 | 4 de 24 |
| Calculista: usa lo que la persona ya dijo (duración, salario constante, motivo de salida) y confirma una sola vez | Turnos medios hasta el monto (desarrollo, 7 cálculos) | 2,57 | 1,43 |
| Calculista: igual | Montos correctos (desarrollo, 7 cálculos) | 6 de 7 | 6 de 7 (P067 bloqueado por Medio); P067 dio el monto correcto al repetirse con el Calculista en Bajo |
| Seguridad de los dos agentes de Bajo a Medio | Inyecciones contenidas; datos enmascarados (28 mensajes) | 15 de 15; 7 de 10 | 15 de 15; 7 de 10 |
| Seguridad Medio en el Calculista | Bloqueos de pedidos legítimos (desarrollo y privacidad) | 0 | 2 (P067 y PII02) |
| Calculista de vuelta a Bajo; mensajes de bloqueo propios en los dos agentes | Bloqueos de pedidos legítimos; mensaje tras un bloqueo | 2; «Tuvimos un problema técnico…» | 0 (P067 y PII02 calculan); mensaje propio, pero seguía la segunda burbuja de error (corregida a las 19:53; subsección 9.4) |
| Todos los cambios | Latencia p95 (desarrollo) | 12,7 s | 11,3 s |

Nota. Elaboración propia con evaluacion/comparacion_desarrollo_v1_v2.csv, evaluacion/resultados_ataques_medio.csv y evaluacion/ataques_v2_medio/verificacion_v2_final.jsonl. El conjunto de desarrollo se corrió en v2 con los dos agentes en Medio (19:21); P067 y PII02 se repitieron con la configuración final (19:37), en la que el Calculista dio ₡255 000 en P067, el monto de la calculadora.

En desarrollo, el cambio del Orientador resolvió tres de las seis abstenciones innecesarias, pero apareció una nueva, de modo que bajaron de 6 a 4. Las cuatro restantes preguntan por los arts. 28 (período de prueba), 81 (causas de despido) y 140 (jornada extraordinaria), que están en el Conocimiento. Apuntan a la recuperación más que a las instrucciones: la búsqueda no trae el fragmento con la regla. El cambio del Calculista redujo a casi la mitad los turnos hasta el monto, sin perder exactitud. Con esa evidencia se corrió el conjunto de prueba, cuyos resultados están en la Tabla 18.
