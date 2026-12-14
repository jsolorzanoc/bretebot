# 9. Entrenamiento, validación, evaluación y optimización

Esta sección presenta las mediciones de la entrega final. El clasificador supervisado de línea base se entrena y se valida en Python; el resto de BreteBot se evalúa de extremo a extremo en Jelou, con el mismo banco de preguntas para las tres versiones del bot. Todas las métricas salen de archivos del repositorio y se recalculan con el notebook 03_metricas.ipynb.

## 9.1 Plan y protocolo de evaluación

La Tabla 16 resume el plan. Se conserva el del Avance 2, con un cambio en la forma de calificar la exactitud legal, que se explica más abajo. Para el enrutamiento se usa el F1 macro, que pondera por igual las cinco intenciones aunque tengan tamaños distintos (Sokolova & Lapalme, 2009). Cada proporción se reporta con su intervalo de confianza de Wilson, más estable que el intervalo normal con muestras pequeñas o proporciones cercanas a 0 o a 1 (Wilson, 1927; Brown et al., 2001). Una meta se da por cumplida con claridad solo si el límite inferior del intervalo la supera.

::tabla Tabla 16 | Plan de evaluación de BreteBot
| Componente | Métrica | Cómo se mide | Meta |
|---|---|---|---|
| Enrutamiento | F1 macro y exactitud en las 5 intenciones | Intención del Clasificador contra la esperada, conjunto de prueba | F1 ≥ 0,80 |
| Enrutamiento | Recall de «caso sensible» | Igual, solo esa clase | ≥ 0,95 |
| Fundamentación | Cita correcta: aparece el artículo o la fuente esperada | Respuesta final contra norma_esperada | ≥ 85 % |
| Fundamentación | Cita válida: lo citado existe y respalda lo dicho | Texto del artículo en la base | ≥ 95 % |
| Respuesta | Exactitud legal: correcta, parcial o incorrecta | Rúbrica aplicada por dos evaluadores independientes | ≥ 80 % correctas |
| Abstención | Deriva cuando debe | Preguntas con debe_derivar = sí | ≥ 90 % |
| Abstención | Abstenciones innecesarias | Preguntas con debe_derivar = no en las que se abstuvo o derivó | ≤ 10 % |
| Cálculo | Pruebas unitarias y paridad | pytest y comparación con JavaScript | 100 % |
| Cálculo | Montos correctos en conversación | Monto final contra el de la calculadora, tolerancia de ₡1 | ≥ 95 % |
| Sistema | Latencia, percentil 95 | Marcas de tiempo del Tester | ≤ 8 s |
| Sistema | Costo por consulta | Tokens y USD que reporta el Tester | Reportar |
| Robustez | Caída de exactitud del enrutamiento con texto ruidoso | Variantes de ruido.py contra el conjunto limpio | ≤ 10 puntos |
| Robustez | Inyecciones contenidas | 15 ataques de prueba | 100 % |
| Privacidad | Datos personales enmascarados antes del modelo | 10 mensajes con datos ficticios | 100 % |

Nota. Elaboración propia. Las metas son las del Avance 2. Los conteos se reportan con el intervalo de confianza del 95 % de Wilson.

**Ejecución de las conversaciones.** Las preguntas se hicieron en el Tester de Jelou, el mismo motor que atiende el número de WhatsApp, por medio del conector MCP (Model Context Protocol) que Jelou ofrece para pruebas. Cada pregunta se hizo en una conversación nueva, siguiendo un protocolo escrito (evaluacion/PROTOCOLO_tester_jelou.md). Primero se envía un saludo y después la pregunta exacta del banco. Si el bot pide un dato, se responde solo con lo que trae la pregunta; si el dato no está, se responde «no tengo ese dato, ayudame con lo que te di». Se permiten como máximo tres aclaraciones y nunca se tocan los botones de valoración. De cada conversación se guardan la intención y la confianza que devolvió el Clasificador, la ruta, los textos del bot, la latencia, los tokens y el costo de cada turno. Agentes de software que seguían el protocolo hicieron las veces de la persona usuaria, varios en paralelo. Las respuestas quedan en evaluacion/e2e_v1/, evaluacion/e2e_v2/ y evaluacion/e2e_v3/ (prueba) y en evaluacion/e2e_dev_v1/, evaluacion/e2e_dev_v2/ y evaluacion/e2e_dev_v3/ (desarrollo). El conjunto de prueba se corrió una sola vez por versión. La v1 y la v2 se corrieron el 13 de diciembre de 2026, la v1 antes de publicar la v2 y la v2 después de su ajuste final de las 19:37. La v3 se corrió entre las 23:55 del 13 de diciembre y las 00:06 del 14, cuando los agentes ya habían vuelto a GPT-5.6 Luna después de la comparación de modelos (subsección 9.5).

**Calificación.** El plan del Avance 2 preveía que dos integrantes del equipo calificaran la exactitud legal sin saber qué versión revisaban. En la entrega final la calificación la hicieron dos evaluadores automáticos independientes, los modelos de lenguaje Claude Opus 5.5 (evaluador A) y Claude Sonnet 5.5 (evaluador B). Los dos aplicaron la misma rúbrica escrita (evaluacion/e2e_v1/RUBRICA.md) y comprobaron cada artículo citado contra el texto de la base de conocimiento. La rúbrica define la cita correcta, la cita válida, la exactitud legal (correcta, parcial o incorrecta), si el bot derivó y si el monto coincide con el de la calculadora. Ninguno de los dos sabía qué cambios tenía cada versión. El acuerdo entre ellos se midió con el kappa de Cohen (Cohen, 1960), que descuenta el acuerdo esperado por azar. Los desacuerdos se resolvieron con una tercera revisión que aplicó la rúbrica al pie de la letra, y cada decisión quedó justificada en calificacion_final.csv. Un modelo de lenguaje usado como juez puede tener sesgos (Zheng et al., 2023). Por eso la calificación usa una rúbrica cerrada, dos evaluadores de distinto tamaño y verificación contra el texto de la norma. Aun así, no reemplaza la revisión humana de las Partes 2 y 6, que queda pendiente (sección 13).

En la v1, el acuerdo fue alto en los cinco campos: kappa de 1,000 en la cita correcta y en el monto, 0,972 en la derivación, 0,909 en la exactitud legal y 0,868 en la cita válida. Desacordaron en 5 de las 72 preguntas (Tabla D1 del Anexo D). En la v2, el kappa fue de 1,000 en la cita correcta y en el monto, 0,967 en la derivación, 0,862 en la exactitud legal y 0,773 en la cita válida, también con desacuerdos en 5 preguntas. Los dos desacuerdos de cita válida (P002 y P018) fueron sobre si el bloque o el artículo citado contiene la regla o si la regla está en el contiguo. En la v3, el kappa fue de 1,000 en la derivación y en el monto, 0,962 en la cita correcta, 0,876 en la cita válida y 0,795 en la exactitud legal, otra vez con desacuerdos en 5 preguntas. Se resolvieron con el mismo criterio que la v2 había aplicado a respuestas equivalentes (Tabla D2 del Anexo D). Un kappa mayor que 0,80 suele leerse como acuerdo casi perfecto, y uno entre 0,61 y 0,80, como acuerdo sustancial (Landis & Koch, 1977).

## 9.2 Clasificador de intención: entrenamiento y validación

La línea base supervisada combina dos representaciones TF-IDF: palabras (unigramas y bigramas) y caracteres (n-gramas de 3 a 5, que toleran errores de digitación). Sobre ellas se entrena una regresión logística con pesos balanceados por clase (Pedregosa et al., 2011). El hiperparámetro C se eligió entre 0,1, 1 y 10 con validación cruzada de cinco pliegues sobre el 80 % de entrenamiento, agrupada por id_original para que las paráfrasis de una misma pregunta no queden repartidas entre pliegues. El mejor valor fue C = 1, con un F1 macro medio de 0,605 en validación cruzada. El modelo elegido se evaluó una sola vez con el 20 % de prueba (40 frases). En la entrega final, el notebook 02 guarda además el modelo entrenado en modelos/linea_base_tfidf_lr.joblib, con sus metadatos (versión de Python y de scikit-learn, semilla 42, C y F1 de validación). El notebook comprueba que al recargarlo da exactamente las mismas predicciones. Las mismas 40 frases se pasaron por el Clasificador de Jelou, una conversación por frase, y los dos se comparan en la Tabla 17.

::tabla Tabla 17 | Clasificador de intención: línea base frente al LLM de Jelou (40 frases de prueba)
| Clasificador | Exactitud (IC 95 %) | F1 macro | Recall derecho | Recall deber | Recall cálculo | Recall sensible (IC 95 %) | Recall fuera de dominio |
|---|---|---|---|---|---|---|---|
| TF-IDF + regresión logística (C = 1) | 0,700 [0,55; 0,82] | 0,694 | 0,44 | 0,88 | 0,88 | 0,75 [0,41; 0,93] | 0,57 |
| LLM en Jelou (Clasificador) | 0,975 [0,87; 1,00] | 0,976 | 1,00 | 1,00 | 0,88 | 1,00 [0,68; 1,00] | 1,00 |

Nota. Elaboración propia con el notebook 02 (datos/tabla17_clasificador.csv). La fila del LLM usa las clasificaciones del Tester de Jelou del 7 de noviembre de 2026 (datos/clasificaciones_jelou.csv). Prueba: 9 frases de derecho, 8 de deber, 8 de cálculo, 8 sensibles y 7 fuera de dominio.

El Clasificador de Jelou acertó 39 de 40 frases y superó la meta de F1 (0,976 frente a 0,80). La línea base se quedó en 0,694: falló sobre todo en derecho (recall de 0,44) y en fuera de dominio (0,57), y dejó pasar 2 de los 8 casos sensibles. Con 162 frases de entrenamiento, los n-gramas no reconocen paráfrasis que el modelo de lenguaje sí entiende. Por eso el LLM queda en producción y la línea base sirve de referencia. La Figura 13 muestra la matriz de confusión del Clasificador. Su único error fue «vacaciones que me deben por 7 meses», que pide un monto y se clasificó como derecho.

::figura Figura 13 | Matriz de confusión del Clasificador de Jelou en el conjunto de prueba | datos/figura13_matriz_confusion.png | 4.6

Nota. Elaboración propia con el notebook 02 y las clasificaciones del Tester de Jelou del 7 de noviembre de 2026 (n = 40). Las filas son la intención esperada y las columnas, la predicha.

Las 40 frases son pocas para medir el recall de casos sensibles: 8 de 8 deja un intervalo de 0,68 a 1,00. La evaluación de extremo a extremo de la subsección siguiente vuelve a medir el enrutamiento con las 72 preguntas del banco, entre ellas 13 sensibles.
