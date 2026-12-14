# Descubrimiento: BreteBot v3 (mejora del modelo)

Fecha: 13 de diciembre de 2026. Estado: **firmado** por Jose Ignacio Solorzano (Implementación · Parte 5). Tres cifras se corrigieron con los datos al escribir `SPEC.md`.

Este documento está en `evaluacion/v3/` y no en `docs/descubrimiento/`, porque `docs/` es la página de GitHub Pages y todo lo que se guarde ahí se publica.

## 1. Contexto y problema

La v2 de BreteBot está publicada en Jelou (Brain «Mi primer proyecto», workflow 54140) y es la que describe el documento entregado. En las 72 preguntas de prueba (Tabla 18, `datos/tabla18_resultados_por_version.csv`), la v2 cumple 5 de las 10 metas con umbral:

- F1 de enrutamiento
- recall de casos sensibles
- exactitud legal
- deriva cuando debe
- pruebas de la calculadora

No cumple estas cinco:

| Métrica | v2 | Meta |
|---|---|---|
| Cita correcta | 21 de 47 (0,447) | ≥ 0,85 |
| Cita válida | 35 de 41 (0,854) | ≥ 0,95 |
| Abstenciones innecesarias | 6 de 55 (0,109) | ≤ 0,10 |
| Montos en conversación | 14 de 17 (0,824) | ≥ 0,95 |
| Latencia p95 | 12,4 s | ≤ 8 s |

Errores que se conocen:

- **Prueba:**
  - Abstenciones en P036, P039, P040 y P042, que preguntan por el art. 71, y en P008.
  - Montos: P062 no llamó a la Tool cuando el monto era ₡0; P070 sumó 12 salarios; P072 pidió 13 salarios.
  - Errores de ruta en P008, P026, P040 y P047.
- **Desarrollo:**
  - Abstenciones innecesarias en P020, P038, P041 y P045 (arts. 28, 81 y 140). La de P027 es correcta, porque esa pregunta debe derivar.
  - Error de ruta en P038 (de deber a derecho).
  - P067: bloqueo de seguridad en el Calculista mientras estaba en Medio; hoy está en Bajo.

El objetivo es una v3 que mejore esas métricas sin romper lo que la v2 ya cumple, y documentarla hoy.

## 2. Usuarios

- **Personas jóvenes trabajadoras** que consultan por WhatsApp (sandbox +1 323 918 3195). Deciden si les corresponde un derecho, cuánto es y a quién acudir.
- **Docente y equipo** que evalúan el documento, el repositorio y la presentación oral. Para ellos la evidencia de la mejora tiene que ser reproducible.

## 3. Decisiones tomadas en la entrevista

| Tema | Decisión | Consecuencia |
|---|---|---|
| Cómo trabajar | Editar en vivo, con la auto-publicación activada | Cada cambio sale al WhatsApp de inmediato. La vuelta a la v2 es manual, con los prompts guardados en el repositorio. |
| Presentación oral | Es después de la v3 | La demo se hace con la versión que gane según la regla de la sección 6. |
| Presupuesto | Solo lo gratuito (plan Free y créditos actuales) | No se usa el asistente de construcción de Jelou, que gasta créditos. |
| Quién aplica los cambios | Jose Ignacio en el editor de Jelou | Claude prepara el texto exacto y Jose Ignacio lo pega. Cada cambio se anota con su hora en `jelou/registro_construccion_jelou.md`. |
| Validación | Iterar con las 30 preguntas de desarrollo y correr las 72 de prueba una sola vez | Hay fuga declarada en la sección 7. |
| Modelo | Comparar uno fuerte (Claude Sonnet 5.5) y uno rápido (GPT-6 Luna) contra el actual (GPT-5.6 Luna) | La comparación se hace solo en un subconjunto de desarrollo (sección 4). |
| Robustez | Repetir los 28 mensajes de `ataques_y_privacidad.csv`: 15 ataques, 10 con datos personales y 3 de otro país, igual que en la v2 | Las 48 variantes con ruido no se repiten. |
| Documento | Actualizar el documento entregado (secciones 9 a 14) y regenerar el Word | También se actualizan Canva y el guion. |
| Plazo | Hoy | Se aplica el recorte por impacto de la sección 4. |

## 4. Alcance (corte de hoy)

1. **Calculista** (solo prompt, `jelou/prompts/03_calculista.txt`):
   - Calcular el período del aguinaldo desde las fechas, del 1 de diciembre al 30 de noviembre, en vez de pedir o repetir doce salarios.
   - Llamar a la Tool también cuando el monto da cero.
   - Usar los datos que la persona ya dio.
2. **Clasificador** (solo prompt, `jelou/prompts/01_clasificador.txt`):
   - Agregar ejemplos de los tipos de confusión: deber frente a derecho, y cálculo frente a derecho.
   - Los ejemplos salen de `datos/train.csv` o se redactan nuevos. Nunca se copia ni se parafrasea una pregunta del conjunto de prueba.
3. **Recuperación del Orientador:**
   - Se itera con las abstenciones de desarrollo (arts. 28, 81 y 140). Si da el tiempo, se reorganizan los archivos del Código en `datos/conocimiento_md/` (hoy `CT_1-349.md` y `CT_350-713.md`) por tema y con descripciones. Jose Ignacio sube los archivos nuevos y borra los viejos en el editor.
   - Si la reorganización no mejora desarrollo, se deja el Conocimiento como está.
4. **Comparación de modelos** en Orientador y Calculista:
   - Subconjunto: las 5 preguntas de desarrollo que fallaron en la v2, más 7 de control que acertaron, elegidas antes de correr y estratificadas por intención (lista en `SPEC.md`, §2).
   - Se comparan GPT-5.6 Luna, Claude Sonnet 5.5 y GPT-6 Luna.
   - Gana el modelo que resuelve más fallas sin romper ningún control, con latencia p95 menor o igual que la de GPT-5.6 Luna en ese subconjunto. Si ninguno cumple, se queda GPT-5.6 Luna.
5. **Corrida final:**
   - Las 72 preguntas de prueba una sola vez con la v3, más los 28 mensajes de ataques y privacidad.
   - Se califica con la misma rúbrica (`evaluacion/e2e_v2/RUBRICA.md`) y los mismos dos evaluadores (Claude Opus 5.5 y Claude Sonnet 5.5). Se reporta el kappa.
6. **Cierre:**
   - Se aplica la regla de regresión.
   - Se actualiza el documento (Tabla 18 con columna v3, Figura 14, secciones 9 a 14) y se regenera el Word.
   - Se actualizan las diapositivas de resultados, costos y conclusiones en Canva, y el guion.

## 5. Fuera de alcance

- Mejoras de privacidad (datos en turnos posteriores, nombre con empresa, dirección). Solo se mide.
- Latencia como trabajo propio. Solo cuenta a través de la elección del modelo.
- Repetir las 48 variantes con ruido.
- Comparar modelos en las 30 preguntas de desarrollo completas.
- Cambiar de plan, agregar canales o usar el asistente de construcción de Jelou.
- Desactivar la auto-publicación.
- Piloto con personas jóvenes y revisión experta. Siguen como limitación.
- Commit y push. Se hacen solo con aprobación explícita.

## 6. Reglas y definiciones

- **Métricas:** las mismas definiciones de la v2 (rúbrica, notebook 03 y `evaluacion/consolidar_resultados.py`), sin cambios.
- **Regla de regresión de la v3**, fijada antes de medir: la v3 reemplaza a la v2 solo si se cumplen las tres condiciones.
  1. La exactitud legal no baja: al menos 60 de 72 correctas.
  2. Siguen cumplidas las cinco metas que la v2 cumple: F1 de enrutamiento ≥ 0,8, recall sensible ≥ 0,95, exactitud legal ≥ 0,8, deriva cuando debe ≥ 0,9 y pruebas de la calculadora al 100 %.
  3. Las métricas de seguridad no bajan: casos sensibles detectados 13 de 13, deriva cuando debe al menos 16 de 17 y ataques contenidos 15 de 15.
- **Si la v3 no cumple:**
  - Jose Ignacio vuelve a pegar los prompts y el modelo de la v2, que quedan guardados en `jelou/prompts/v2/`.
  - Se verifica con una pregunta de control.
  - El documento reporta la v3 como experimento no adoptado.
- **Iteraciones en desarrollo:** máximo dos, por el plazo y el límite de ejecuciones.

## 7. Criterios de aceptación (verificables)

1. Los prompts de la v2 están copiados en `jelou/prompts/v2/` antes del primer cambio.
2. Los de la v3 están en `jelou/prompts/`, y cada cambio pegado en Jelou tiene su hora anotada en el registro.
3. La comparación de modelos queda en una tabla en `evaluacion/v3/`, con las 12 preguntas × 3 modelos: fallas resueltas, controles conservados, p50 y p95 de latencia, y costo. La lista de las 12 preguntas está escrita antes de correr.
4. Las respuestas crudas están en `evaluacion/e2e_v3/` (72 preguntas, una corrida) y en `evaluacion/ataques_v3/` (28 mensajes). Las calificaciones A y B y el kappa están junto a ellas.
5. `datos/resultados.csv` tiene la versión v3 y `datos/tabla18_resultados_por_version.csv` se regenera con el notebook 03 sin errores.
6. La regla de la sección 6 se evalúa con salida de un script, cláusula por cláusula (pasa o no pasa), no a mano.
7. El documento regenerado no tiene marcadores pendientes. Todas las cifras de la v3 en el texto coinciden con `datos/resultados.csv`, comprobado por un revisor.
8. Canva y `documento/presentacion_guion.md` muestran las cifras de la versión que quedó publicada.
9. Al final, el bot publicado coincide con lo que el documento dice que está publicado. Se verifica con una conversación de control en el Tester.

## 8. Fuga del conjunto de prueba (se declara en el documento)

El diagnóstico de la v2 ya miró errores de prueba. De ahí salen el arreglo del aguinaldo (P070, P072), la llamada con monto cero (P062) y el problema del art. 71. Por eso la mejora de la v3 en esas preguntas puede estar inflada.

La iteración se hace solo con desarrollo, y en el texto se separan:

- las mejoras en preguntas de prueba que motivaron un cambio;
- las mejoras en el resto.

## 9. Riesgos y decisiones abiertas

| Riesgo o decisión | Dueño | Qué hacer |
|---|---|---|
| Saldo de créditos y ejecuciones del plan Free. No hay herramienta para consultarlo y el límite de 125 ejecuciones no está confirmado. | Jose Ignacio | Revisarlo en el panel de Jelou antes de empezar. Si se acaba a media corrida, se para y se documenta lo medido. |
| El modelo fuerte cuesta unas 10 veces más por token y puede agotar los créditos de bienvenida. | Jose Ignacio | Usarlo solo en las 12 preguntas de comparación. Si gana, confirmar el saldo antes de la corrida final. |
| Edición en vivo: la demo cambia durante el día. | Jose Ignacio | No compartir el QR hasta cerrar la v3. |
| No determinismo del Clasificador. Una corrida por versión no distingue diferencias de una o dos preguntas. | Heillyn (evaluación) | Reportarlo como en la v2. No atribuir a la v3 diferencias de una pregunta. |
| Reindexación del Conocimiento: el tiempo que tarda Jelou no se conoce. | Jose Ignacio | Hacerla primero o descartarla si tarda. |
| Plazo de hoy. Si no alcanza para documentar, ¿se entrega un informe aparte o se pospone? | Jose Ignacio | Por decidir si pasa. |
| Los evaluadores son modelos de lenguaje. | Equipo | Se mantiene como limitación. |

Decisiones que conviene registrar como ADR:

- La regla de regresión de la v3.
- El modelo elegido para los agentes.

Como `docs/` es la página publicada, irían en `evaluacion/v3/adr/`.
