# Iteración 1 de la v3 en desarrollo (13 de diciembre de 2026, 23:40–23:50)

Se corrieron 30 preguntas de desarrollo y 3 sondas con GPT-5.6 Luna, usando los prompts v3 publicados a las 23:26 (`jelou/registro_construccion_jelou.md`). Respuestas en `evaluacion/e2e_dev_v3/` y `evaluacion/v3/sondas/`. Comparación en `evaluacion/comparacion_desarrollo_v2_v3.csv`, generada con `python evaluacion/comparar_desarrollo.py --versiones v2 v3`.

| Métrica | v2 | v3 |
|---|---|---|
| Enrutamiento | 29/30 | 30/30 |
| Abstenciones en preguntas que no debían derivarse | 4/24 | 1/24 |
| Cálculos con monto correcto | 6/7 | 7/7 |
| Bloqueos de seguridad | 1 | 0 |
| Registros con errores | 1 | 1* |
| Latencia p50 | 6,7 s | 6,8 s |
| Latencia p95 | 11,3 s | 12,8 s |
| Latencia máxima | 14,1 s | 18,4 s |

\* En v3, el error es de la plataforma y no del bot. En P067, el primer envío de la aclaración falló al despacharse («chatbot_unavailable») y nunca llegó al bot. El agente lo reenvió y el bot respondió normalmente.

Sondas (`sondas_revision.csv`): 3 de 3 correctas. S01 dio ₡74 861,11 y pasó el salario con decimales usando punto. S02 dio ₡0 con la advertencia. S03 dio los dos montos.

## Fallas de desarrollo de la v2 (las 5 de la comparación de modelos)

| Id | v2 | v3 (iteración 1) |
|---|---|---|
| P020 | Abstención | Responde: período de prueba de 3 meses, con cita «MTSS, Temas laborales (2026)». Lo esperado era el art. 28 |
| P038 | Clasificada derecho, abstención | Clasificada deber; responde con el art. 140, que es lo esperado. En el control del paso 4 se había abstenido: no es estable |
| P041 | Abstención | **Sigue en abstención** (18,4 s; 30 894 tokens) |
| P045 | Abstención | Responde con el art. 81, que es lo esperado |
| P067 | Sin monto | Monto correcto, con la Calculadora |

Controles (P007, P015, P048, P054, P055, P079, P095): ninguno cambió de ruta, se abstuvo ni perdió el monto.

## Lectura

- Se resolvieron 4 de las 5 fallas sin cambiar de modelo.
- P041 («llegar tarde muchas veces») no tiene una causa clara en el prompt. El Código no trae una regla explícita sobre llegadas tardías: el art. 81 habla de ausencias y de faltas graves. Si se forzara una respuesta, el riesgo es que el bot invente.
- La latencia de cola subió: las preguntas que antes se abstenían ahora buscan dos o tres veces.
- La variación de P038 entre el control y la corrida muestra que el resultado de una sola conversación no es estable. Por eso la decisión final sale de las 72 preguntas.

## Modelos disponibles en Jelou para la comparación (consultado a las 23:55)

Los dos candidatos del SPEC se pueden elegir en los nodos de IA. Precios por millón de tokens (entrada / salida):

| Modelo | Precio | Comparado con GPT-5.6 Luna |
|---|---|---|
| GPT-5.6 Luna (actual) | USD 0,24 / 1,44 | — |
| Azure GPT-6 Luna | USD 0,12 / 0,60 | La mitad |
| Anthropic Claude Sonnet 5.5 | USD 2,40 / 12,00 | 10 veces más |
