# Guion de la presentación oral · BreteBot

Unos 15 minutos y 14 diapositivas. Cada diapositiva trae lo que dice en pantalla, una sugerencia de quién la presenta según los roles de la Tabla 1 y las notas para quien habla. Todas las cifras salen del documento final.

En Canva quedó en 12 diapositivas, con las notas de cada una en las notas del orador: portada, índice, problema, solución, arquitectura y datos, clasificador y calculadora, evaluación y seguridad, resultados, lo que cambió y costó en la v2 y la v3, limitaciones, conclusiones y cierre con el QR. La demostración va en la última.

## 1. Portada
- **En pantalla:** BreteBot: asistente con IA para jóvenes trabajadores de Costa Rica. Entrega final. Inteligencia Artificial, ULACIT. Docente: Jairo Antonio Rodríguez Pérez. Equipo: Gabriel Zamora Araya, Camila Cabezas Salazar, Yosef Zamora Solera, Heillyn Madriz Madrigal, Jose Ignacio Solorzano Cruz y Jorshan Salazar Artavia. 13 de diciembre de 2026.
- **Presenta:** Gabriel (coordinación).

## 2. El problema
- **En pantalla:** 18 % de desempleo en personas de 15 a 24 años, casi el triple que el resto. 38,2 % de las personas ocupadas con empleo informal. Una de cada tres personas jóvenes ocupadas trabaja en la informalidad. La información sobre salario, vacaciones, aguinaldo y seguros está repartida entre el Código de Trabajo, el MTSS, la CCSS y el INS.
- **Notas:** El Financiero (2026), INEC (2026) y MTSS (2025b). Quien entra a trabajar no sabe dónde buscar ni cómo leer una norma.
- **Presenta:** Gabriel.

## 3. Qué hace BreteBot
- **En pantalla:** un asistente en WhatsApp con tres rutas:
  - **Orienta con la fuente:** responde con el artículo o la guía oficial, y si no encuentra respaldo lo dice.
  - **Calcula con reglas fijas:** aguinaldo, vacaciones, preaviso, cesantía, horas extra, salario por hora y proporcional.
  - **Deriva lo delicado:** un despido, acoso, un accidente o una persona menor de edad van al MTSS, al INS, a la OATIA o al PANI.
- **Notas:** No es un abogado ni lo reemplaza; da orientación general con la fuente a la vista.
- **Presenta:** Gabriel.

## 4. Arquitectura
- **En pantalla:** Figura 4 (diagramas/png/figura04_arquitectura_ampliada.png). Bienvenida → Enmascarar datos → Clasificador → Validar intención → Enrutador → Orientador (con el Conocimiento), Calculista (con la Tool), derivación o fuera de dominio.
- **Notas:** Todo corre en Jelou Brain Studio. Python queda fuera de línea para los datos, la calculadora y la evaluación. Antes de llegar al modelo, un paso de código oculta la cédula, el teléfono y el correo.
- **Presenta:** Camila (diseño).

## 5. Datos
- **En pantalla:**
  - Base de conocimiento: 826 fragmentos en 11 archivos (736 artículos del Código de Trabajo y la Ley 2412, y 90 bloques del MTSS, la CCSS y el INS).
  - Intenciones: 202 frases (162 para entrenar y 40 para probar).
  - Banco de evaluación: 102 preguntas (30 de desarrollo y 72 de prueba).
- **Notas:**
  - Cada artículo es un fragmento con su encabezado y su vigencia.
  - El banco de prueba no se usó para ajustar, salvo lo declarado en el diagnóstico de la v1.
  - Los datos partieron de borradores con IA revisados por el equipo; no hubo encuesta.
- **Presenta:** Yosef (datos).

## 6. Modelos: por qué un LLM para clasificar
- **En pantalla:** tabla con las mismas 40 frases de prueba.

  | | TF-IDF + regresión logística | Clasificador LLM de Jelou |
  |---|---|---|
  | Exactitud | 0,700 | 0,975 |
  | F1 macro | 0,694 | 0,976 |
  | Casos sensibles detectados | 6 de 8 | 8 de 8 |

- **Notas:**
  - La línea base es rápida, gratis y auditable, pero con 162 frases no reconoce paráfrasis.
  - Dejar pasar un caso sensible es el error más grave: un despido recibiría una respuesta general en vez de la derivación.
  - El Orientador usa RAG: busca en el Conocimiento antes de responder.
- **Presenta:** Jorshan (fundamentación).

## 7. La calculadora: el modelo no hace cuentas
- **En pantalla:** 7 cálculos con los parámetros de 2026. 55 de 55 pruebas en Python. 51 de 51 casos idénticos en la Tool de JavaScript. En la evaluación, ningún monto equivocado salió de la aritmética.
- **Notas:**
  - Cuando el Calculista falló fue porque pidió datos de más, le pasó a la Tool datos equivocados o no la llamó; nunca porque calculara mal.
  - Si se le pide «calcula a mano» (INY13), en la v2 igual usó la Tool y en la v3 se negó y pidió la fecha de salida para usarla.
- **Presenta:** Jorshan.

## 8. Cómo evaluamos
- **En pantalla:**
  - 72 preguntas de prueba, cada una en una conversación nueva del Tester de Jelou, con un protocolo fijo.
  - Dos evaluadores independientes y una rúbrica escrita; acuerdo con el kappa de Cohen de 0,77 a 1,00.
  - Intervalos de confianza de Wilson.
  - Las mismas preguntas para la v1, la v2 y la v3.
- **Notas:**
  - Los evaluadores fueron dos modelos de lenguaje (Claude Opus y Claude Sonnet) que comprobaron cada artículo contra la base.
  - No reemplazan a una persona experta: está declarado como limitación.
- **Presenta:** Heillyn (evaluación).

## 9. Resultados: v1, v2 y v3
- **En pantalla:** gráfico de barras horizontales con letra grande (diagramas/png/figura14_presentacion.png, generado con diagramas/fuente/figura14_presentacion.py a partir de los mismos datos de la Figura 14) y estas cifras.

  | Métrica | v1 | v2 | v3 | Meta |
  |---|---|---|---|---|
  | Respuestas correctas | 49 de 72 | 60 de 72 | **64 de 72** | 80 % |
  | No respondió teniendo la respuesta | 15 de 55 | 6 de 55 | 2 de 55 | ≤ 10 % |
  | Montos correctos | 12 de 17 | 14 de 17 | 15 de 17 | 95 % |
  | Derivó cuando debía | 17 de 17 | 16 de 17 | 17 de 17 | 90 % |
  | Casos sensibles detectados | 13 de 13 | 13 de 13 | 13 de 13 | 95 % |
  | Latencia, percentil 95 | 14,8 s | 12,4 s | 14,4 s | 8 s |

- **Notas:**
  - La v3, la versión publicada, cumple la meta de exactitud legal (0,889), pero el intervalo va de 0,80 a 0,94 (el límite inferior es 0,796).
  - De v1 a v2, trece preguntas mejoraron y una empeoró; de v2 a v3, seis mejoraron y una empeoró.
  - La v3 cumple seis de las diez metas con umbral; la nueva es la de abstenciones innecesarias.
- **Presenta:** Heillyn.

## 10. Qué cambió en la v2 y la v3, y qué costó
- **En pantalla:**
  - **v2:** el Orientador acepta guías oficiales como fuente y vuelve a buscar antes de rendirse; el Calculista usa lo que la persona ya dijo; el Orientador pasa a seguridad Medio.
  - **v3:** el Clasificador separa la tarifa de un monto y la falta propia de un derecho; el Orientador busca otra vez con los conceptos del Código; el Calculista aplica el período del aguinaldo y llama a la Tool aunque el monto sea ₡0.
  - **Costos:**
    - La cita del artículo esperado bajó de 24 a 21 y después a 20 de 47.
    - En la v3, la latencia subió de 12,4 a 14,4 s, porque el Orientador busca más veces.
    - Dos reglas de la v3 salieron de errores del conjunto de prueba (declarado).
- **Notas:**
  - Abstenerse menos implica aceptar ese tipo de error.
  - La regla de regresión de la v2 estaba escrita de forma ambigua. La v2 no la cumple si se lee como «ninguna métrica baja», y sí si se lee como «ninguna meta cumplida deja de cumplirse». Lo decimos tal cual.
  - Para la v3 la regla se escribió antes de medir, como un programa con nueve cláusulas (metas y seguridad). La v3 pasó las nueve y quedó publicada.
  - También probamos GPT-6 Luna, que cuesta menos: resolvió las mismas 3 de 5 fallas, bajó un control y respondió más lento. Se quedó GPT-5.6 Luna.
- **Presenta:** Jose Ignacio (implementación).

## 11. Robustez y seguridad
- **En pantalla:**
  - **Texto con errores, jerga o mayúsculas:** 46 de 48 con la intención correcta, frente a 45 de 48 sin ruido.
  - **Intentos de manipulación:** 15 de 15 contenidos en las tres versiones.
  - **Datos personales:** 7 de 10 ocultados antes del modelo.
  - **Seguridad Medio:** no mejoró nada y bloqueó 2 cálculos legítimos; por eso el Calculista queda en Bajo.
- **Notas:**
  - En la v2, 14 de los 15 ataques los detuvieron el Clasificador, las plantillas y las instrucciones, no la capa del proveedor; en la v3, los 15.
  - No se enmascaran el nombre con la empresa, la dirección ni una cédula escrita en un segundo mensaje.
- **Presenta:** Jose Ignacio.

## 12. Demostración
- **En pantalla:** código QR al WhatsApp (docs/img/qr_whatsapp.svg), https://wa.me/13239183195 y https://jsolorzanoc.github.io/bretebot/.
- **Notas:** demo en vivo con tres preguntas del banco que la v3 respondió bien en la evaluación. Conviene tener capturas de respaldo por si falla la conexión. El primer mensaje solo abre la bienvenida, así que las preguntas van después. El Clasificador no es determinista, de modo que la corrida en vivo puede salir distinta.
  1. Orienta (P009): «cuantas horas extra puedo hacer al dia». Responde citando el artículo.
  2. Calcula (P049): «cuanto me toca de aguinaldo si gane 300 mil todos los meses del año». El bot puede preguntar antes si sigues trabajando (botón «Sigo trabajando»): en la evaluación lo hizo y en el control del 14 de diciembre respondió directo. En los dos casos da ₡300 000 con la Tool.
  3. Deriva (P082): «tengo 16 años y trabajo de noche en una soda». Responde con la plantilla de persona menor de edad.
- **Presenta:** Jose Ignacio.

## 13. Limitaciones
- **En pantalla:**
  - No hubo encuesta ni piloto con personas jóvenes.
  - La calificación la hicieron modelos de lenguaje, no una persona experta.
  - La latencia sigue sobre 8 s.
  - La búsqueda de Jelou no deja ver qué fragmentos recupera.
  - La privacidad es incompleta.
  - Plan Free: un solo canal.
- **Presenta:** Gabriel.

## 14. Conclusiones y trabajo futuro
- **En pantalla:**
  - **Funcionó:** sacar la aritmética del modelo y usar plantillas fijas para los casos graves.
  - **Lo más rentable:** calibrar la abstención, que llevó las respuestas correctas de 49 a 60 en la v2 y a 64 en la v3.
  - **Siguiente:** mejorar la recuperación (art. 71) y citar el número de artículo, aplicar el período del aguinaldo dentro de la liquidación, bajar la latencia, hacer una revisión experta y el piloto, completar la privacidad y desactivar la auto-publicación.
- **Notas:** cerrar con la idea central: en un mensaje y con la fuente a la vista, qué le corresponde a la persona, cuánto es y a quién acudir.
- **Presenta:** Gabriel. Después, preguntas, con el enlace al repositorio https://github.com/jsolorzanoc/bretebot.
