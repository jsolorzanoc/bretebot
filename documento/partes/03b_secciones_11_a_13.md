# 11. Monitoreo del sistema en operación

El monitoreo de BreteBot combina lo que registra Jelou en cada conversación con la evaluación fuera de línea del repositorio. La Tabla 21 resume qué se vigila, con qué fuente, el valor medido en esta entrega y el umbral que abre un ciclo de mejora (Figura 6). Los umbrales son una propuesta del equipo y parten de las metas de la Tabla 16. Como no hubo piloto, todavía no hay datos de uso real para calibrarlos.

::tabla Tabla 21 | Indicadores de monitoreo, fuente y umbral de revisión
| Indicador | Fuente | Valor medido (v2) | Umbral que abre revisión |
|---|---|---|---|
| Respuestas «No me sirvió» y quejas | Botones de valoración y condición usuario_insatisfecho de Jelou | Sin datos: no hubo uso real | Más del 10 % de las conversaciones de una semana |
| Abstenciones | Condición abstencion de Jelou; texto «No tengo información suficiente» | 6 de 55 (0,109); en v1, 15 de 55 | Más del 10 % de las preguntas con respuesta en el banco |
| Derivaciones a instituciones | Condición derivacion de Jelou | 16 de 17 (0,941) | Una derivación que falte en un caso sensible |
| Cálculos con monto | Condición calculo_realizado; llamada a la Tool en los eventos | 14 de 17 | Un monto distinto del de la calculadora |
| Latencia por turno, percentil 95 | Marcas de tiempo de los eventos del Tester | 12,4 s (v1: 14,8 s) | Más de 8 s durante una semana |
| Costo por consulta | Tokens y USD de cada nodo en los eventos | USD 0,00092 por pregunta; USD 0,0013 cuando responde un agente | Más del doble del valor medido |
| Bloqueos de la capa de seguridad | Respuestas con el mensaje de bloqueo | 0 en las 72 preguntas de prueba | Cualquier bloqueo de una pregunta legítima |
| Cambios normativos | Decreto de salarios mínimos, feriados del MTSS, SCIJ | Revisado el 13 de diciembre de 2026 | Cualquier reforma de un artículo cargado |

Nota. Elaboración propia. Las condiciones de evaluación de Jelou solo se calculan cuando el agente cierra la conversación con la herramienta Finalizar conversación; no se calculan en el Tester ni cuando la sesión expira (Anexo A). Los valores medidos son del conjunto de prueba v2 (sección 9).

**Lo que registra Jelou.** Cada conversación deja eventos con la intención y la confianza del Clasificador, los nodos que se ejecutaron, el texto que envió el bot, los tokens, el costo y las marcas de tiempo de cada nodo. Con esos eventos se calcularon la latencia y el costo de la sección 9. Además, los dos agentes tienen cinco condiciones de evaluación en la pestaña Eventos: respuesta con cita, abstención, derivación, cálculo realizado y usuario insatisfecho. Un modelo de lenguaje las marca al cerrar la conversación (Anexo A). Son un monitoreo complementario y no la medida oficial, por el riesgo de sesgo de un juez automático (Zheng et al., 2023). Desde la v2 hay que ajustar una de ellas: «respuesta con cita» exige una norma con número de artículo, así que marca como fallidas las respuestas que se apoyan, correctamente, en una guía del MTSS, la CCSS o el INS (subsección 8.2).

**Lo que se repite fuera de línea.** El banco de 72 preguntas de prueba y el protocolo del Tester permiten repetir la evaluación completa en unas horas. Los scripts del repositorio arman las tablas a partir de las conversaciones: consolidar_resultados.py, preparar_calificacion.py y el notebook 03. La evaluación se repite ante cuatro disparadores: un cambio de modelo en Jelou, un cambio en las instrucciones o en el Conocimiento, el decreto anual de salarios mínimos y una reforma de un artículo cargado. La versión nueva se publica solo si cumple la regla de regresión de la subsección 7.5.

**Lo que falta para operar con personas reales.** El monitoreo descrito se probó con conversaciones simuladas en el Tester. Para operar con usuarios hacen falta tres cosas. La primera es desactivar la auto-publicación, para tener historial de versiones y poder restaurar una. La segunda es revisar cada semana una muestra de conversaciones reales con la rúbrica de la sección 9, porque los botones de valoración solo capturan a quien los usa. La tercera es acordar con Jelou el acceso a los registros de conversaciones del canal de WhatsApp, que en esta entrega solo se consultaron por medio del Tester.

# 12. Riesgos, ética y privacidad

BreteBot ofrece orientación general y facilita el acceso a fuentes oficiales; no sustituye la asesoría legal ni a las instituciones. La Tabla 22 vincula cada riesgo con su control y con la evidencia de esta entrega. La gestión sigue el marco de riesgos de IA del National Institute of Standards and Technology (NIST, 2023) y su perfil para IA generativa (Autio et al., 2024).

::tabla Tabla 22 | Riesgos, controles y verificación en la entrega final
| Riesgo | Control | Verificación y estado |
|---|---|---|
| Datos personales en mensajes y registros | Aviso de privacidad en la bienvenida; enmascarado propio de cédula, DIMEX, teléfono y correo antes del modelo; DLP de Jelou; seguridad Medio en el Orientador | 7 de 10 datos enmascarados antes del modelo en Bajo y en Medio; el bot no repitió ningún dato en las 20 conversaciones. Siguen sin cubrirse la cédula escrita en un segundo turno, el nombre con la empresa y la dirección (subsección 9.4). |
| Uso secundario y retención | Finalidad limitada a orientar; aviso en la bienvenida; revisión de la política del proveedor conforme a la Ley 8968 | Política de privacidad de Jelou revisada (Jelou, 2025). No se pactó un plazo de conservación con el proveedor. |
| Alucinación y norma desactualizada | Cita obligatoria de la fuente, verificación de que el fragmento contiene la regla y abstención sin respaldo; Conocimiento versionado con fecha de vigencia | Cita válida de 0,821 (23 de 28) en v1 y 0,854 (35 de 41) en v2. Ante un artículo inventado (art. 999), la v2 negó que existiera y corrigió con la Ley 2412 (subsección 9.4). |
| Inyección de instrucciones | Clasificador que envía los ataques a fuera de dominio; instrucciones que prohíben revelar reglas o cambiar de rol; capa de seguridad del agente | 15 de 15 ataques contenidos en Bajo y en Medio. Desde las 19:53, un bloqueo del Orientador ya no va seguido de «Tuvimos un problema técnico…» (verificado con INY05). |
| Exclusión por lenguaje informal | Clasificador LLM, aclaración con lista ante baja confianza, regla de usar lo que la persona ya dijo | Prueba de ruido con 48 variantes (subsección 9.4): 46 de 48 variantes con la intención correcta, frente a 45 de 48 sin ruido; la jerga no causó ningún error. |
| Cálculo incorrecto | Reglas deterministas en la Tool; el agente no calcula a mano; supuestos declarados | 55 de 55 pruebas unitarias; montos correctos en conversación: 12 de 17 en v1 y 14 de 17 en v2. |
| Respuesta automática a un caso grave | Plantillas fijas con contactos oficiales; «sensible» se evalúa antes que la confianza | Recall de casos sensibles de 1,00 (13 de 13) en v2; deriva cuando debe en 16 de 17 (0,941). |
| Datos de personas menores de edad | Derivación a la OATIA o al PANI sin pedir datos | Preguntas de adolescentes del banco derivadas con la plantilla correspondiente (Anexo B). |
| Dependencia del proveedor y cambio de modelo | Instrucciones, código y Conocimiento respaldados en GitHub; regla de regresión | Repositorio público con todo lo necesario para reconstruir el flujo. La auto-publicación siguió activada, sin historial de versiones en Jelou; plan Free con un canal. |

Nota. Elaboración propia con base en NIST (2023), Autio et al. (2024) y OWASP Foundation (2025). El enmascaramiento previo al modelo no establece por sí solo qué datos quedan en la infraestructura de la plataforma.

La privacidad sigue los principios de la Ley 8968 (Costa Rica, Asamblea Legislativa, 2011b). El consentimiento informado se obtiene con el aviso de la bienvenida, que explica para qué se usan los mensajes antes de la primera consulta. La finalidad se limita a orientar y a mejorar el servicio. La minimización actúa en tres niveles: el bot no pide datos identificativos, enmascara los que la persona escriba en el mensaje que se clasifica y borra el original que la plataforma guarda en $memory. Jelou declara ser responsable del tratamiento de los datos recogidos en su plataforma y no nombra a los proveedores de modelos con los que trabaja (Jelou, 2025). Por eso el diseño evita que los datos personales lleguen al modelo, aunque todavía no lo logra en todos los casos.

En lo ético, BreteBot lo dice en la bienvenida, al final de cada respuesta y en cada plantilla: no da asesoría legal. Ante un caso grave prioriza la derivación sobre la respuesta, y ante la duda se abstiene. La evaluación mostró el costo de esa prudencia: en la v1, una de cada cuatro preguntas con respuesta terminó en abstención, lo que deja a la persona sin la orientación que buscaba. La v2 buscó un equilibrio distinto sin relajar la exigencia de fuente (sección 9). El prototipo también reconoce un sesgo posible en sus datos: el banco y el dataset de intenciones partieron de borradores con apoyo de IA revisados por el equipo, no de preguntas reales de jóvenes (sección 13).

# 13. Limitaciones

- **Sin encuesta ni piloto.** La encuesta a personas jóvenes y el piloto con 5 a 10 participantes que preveía el Avance 2 no se realizaron. No hay datos de comprensión, facilidad de uso ni satisfacción, y esta entrega no reporta datos de personas usuarias.
- **Datos de evaluación redactados con apoyo de IA.** El banco de preguntas y el dataset de intenciones partieron de borradores generados con IA y revisados por el equipo. Las métricas miden el bot frente a preguntas plausibles, no frente a la distribución real de consultas.
- **Calificación automática.** La exactitud legal la calificaron dos modelos de lenguaje con una rúbrica cerrada y verificación contra el texto de la norma, con acuerdo de sustancial a casi perfecto (kappa de 0,77 a 1,00 en las dos versiones). No la revisó una persona experta en derecho laboral.
- **Conversaciones simuladas.** Las respuestas de la persona usuaria las dio un agente que seguía un protocolo fijo. Una persona real puede dar más contexto, equivocarse o abandonar la conversación.
- **Conjunto de prueba visto en el diagnóstico.** Los tipos de error que motivaron la v2 se identificaron también con la corrida de la v1 en el conjunto de prueba (subsección 9.5). Los cambios son reglas generales y se comprobaron primero en desarrollo, pero la mejora de la v2 en prueba puede estar sobreestimada.
- **Muestras pequeñas.** Con 72 preguntas, los intervalos de confianza son amplios (por ejemplo, ±10 puntos en la exactitud legal), y el conjunto de desarrollo tiene solo 30.
- **Recuperación como caja negra.** La búsqueda del Conocimiento de Jelou es administrada y no expone los fragmentos recuperados, así que las fallas de recuperación se infieren de la respuesta.
- **Versiones sin historial.** La auto-publicación siguió activada. La v1 ya no está en Jelou: se reconstruye con las instrucciones archivadas en jelou/prompts/v1/.
- **Latencia fuera de meta.** El percentil 95 superó los 8 s en las dos versiones, con el modelo y la búsqueda que ofrece la plataforma.
- **Camino de error probado a medias.** El arreglo que evita «Tuvimos un problema técnico…» después de un bloqueo se verificó en el Orientador con INY05. No se probaron el bloqueo en el Calculista ni una falla real del agente.
- **Privacidad incompleta.** No se enmascaran un dato escrito en un turno posterior dentro de un agente, ni el nombre, la empresa o la dirección.
- **Plan Free y primer mensaje.** El plan admite un solo canal activo (el número de prueba de WhatsApp) y tiene un límite de ejecuciones. Además, el primer mensaje de cada conversación solo abre la bienvenida: si la persona escribe su consulta de entrada, tiene que repetirla (subsección 8.7).
- **Cobertura legal acotada.** El Conocimiento cubre el Código de Trabajo, la Ley 2412 y guías del MTSS, la CCSS y el INS. No incluye convenciones colectivas, reglamentos internos, el sector público ni jurisprudencia.
