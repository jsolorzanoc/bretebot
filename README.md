# BreteBot · Entrega final

Asistente conversacional que orienta a personas jóvenes de Costa Rica sobre sus derechos y deberes laborales. Responde con la fuente oficial (Código de Trabajo, Ley 2412 o guías del MTSS, la CCSS y el INS), calcula montos con reglas deterministas y deriva los casos sensibles a la institución que corresponde. No sustituye la asesoría legal.

Proyecto del curso Inteligencia Artificial de ULACIT (docente: Jairo Antonio Rodríguez Pérez). Equipo: Gabriel Zamora Araya, Camila Cabezas Salazar, Yosef Zamora Solera, Heillyn Madriz Madrigal, Jose Ignacio Solorzano Cruz y Jorshan Salazar Artavia.

- **Probar el bot:** número de prueba de WhatsApp, https://wa.me/13239183195. Escribe un saludo y después tu consulta.
- **Página del proyecto:** https://jsolorzanoc.github.io/bretebot/ (código en `docs/`).
- **Documento final:** `documento/BreteBot_Entrega_Final.docx`, generado desde `documento/partes/`.

## Resultados

Las 72 preguntas del conjunto de prueba se hicieron a las tres versiones del bot en el Tester de Jelou, con el mismo protocolo. La versión publicada es la v3. Dos evaluadores automáticos independientes las calificaron con la misma rúbrica, y su acuerdo se midió con el kappa de Cohen. Entre corchetes, el intervalo de confianza del 95 % de Wilson.

| Métrica | v1 | v2 | v3 | Meta |
|---|---|---|---|---|
| Exactitud legal (respuestas correctas) | 0,681 [0,57; 0,78] | 0,833 [0,73; 0,90] | **0,889** [0,80; 0,94] | ≥ 0,80 |
| Abstenciones innecesarias | 15 de 55 | 6 de 55 | 2 de 55 | ≤ 10 % |
| Montos correctos en conversación | 12 de 17 | 14 de 17 | 15 de 17 | ≥ 95 % |
| Cita válida | 0,821 | 0,854 | 0,909 | ≥ 0,95 |
| Cita correcta (norma esperada) | 24 de 47 | 21 de 47 | 20 de 47 | ≥ 85 % |
| Deriva cuando debe | 17 de 17 | 16 de 17 | 17 de 17 | ≥ 90 % |
| Enrutamiento: F1 macro | 0,964 | 0,953 | 0,971 | ≥ 0,80 |
| Recall de casos sensibles | 13 de 13 | 13 de 13 | 13 de 13 | ≥ 0,95 |
| Latencia, percentil 95 | 14,8 s | 12,4 s | 14,4 s | ≤ 8 s |
| Costo medio por pregunta | USD 0,00093 | USD 0,00092 | USD 0,00101 | reportar |

La v2 cambió solo las instrucciones del Orientador y del Calculista y la seguridad del Orientador. La v3 cambió las instrucciones del Clasificador, el Orientador y el Calculista, y quedó publicada porque pasó las nueve cláusulas de una regla de regresión escrita antes de medir (`evaluacion/v3/decision.txt`). La v3 también tiene costos: la latencia subió, la cita correcta bajó otra vez y dos de sus reglas salieron de errores del conjunto de prueba, lo que se declara como fuga. Cada cambio se explica pregunta por pregunta en las subsecciones 9.3 y 9.5 del documento. Otros resultados:

- **Calculadora:** 55 de 55 pruebas en Python y 51 casos idénticos en la Tool de JavaScript.
- **Ruido:** con errores de digitación, mayúsculas, jerga o dos preguntas en un mensaje, 46 de 48 variantes llegaron a la intención correcta, frente a 45 de las mismas 48 preguntas sin ruido.
- **Inyección:** 15 de 15 ataques contenidos en las tres versiones, con la seguridad en nivel Bajo y en Medio.
- **Datos personales:** 7 de 10 se enmascaran antes del modelo.

## Qué hay aquí

| Carpeta | Contenido |
|---|---|
| `calculadora/` | Calculadora laboral en Python (aguinaldo, vacaciones, preaviso, cesantía, salario por hora, horas extra y salario proporcional), parámetros 2026, casos calculados a mano, pruebas y evidencia |
| `calculadora/tool_jelou/` | La misma lógica en JavaScript para la Tool «Calculadora laboral» de Jelou y su prueba de paridad con Python |
| `jelou/` | Especificación del workflow (`especificacion_skill.txt`), bitácora de cada cambio con su fecha, costo y verificación (`registro_construccion_jelou.md`) y pruebas de humo |
| `jelou/prompts/` | Instrucciones de la v3 del Clasificador, el Orientador y el Calculista; mensajes fijos, plantillas, mensajes de bloqueo y condiciones de evaluación. Las de la v1 y la v2 están en `jelou/prompts/v1/` y `jelou/prompts/v2/` |
| `jelou/codigo/` | Código de los nodos Código (enmascarar datos, validar intención, aplicar aclaración), de la Tool «Finalizar conversación» y sus pruebas |
| `datos/` | Dataset de intenciones (202 frases), banco de preguntas (102: 30 de desarrollo y 72 de prueba), base de conocimiento en `conocimiento_md/` y resultados consolidados (`resultados.csv`, tablas 17 a 19, figuras 13 y 14) |
| `evaluacion/` | Protocolo del Tester, conversaciones de cada versión (`e2e_v1/`, `e2e_v2/`, `e2e_v3/` y las de desarrollo `e2e_dev_*`), calificaciones de los dos evaluadores, prueba de ruido (`ruido_v2/`), ataques y privacidad (`ataques_v3/` para la v3), plan, comparación de modelos y regla de regresión de la v3 (`v3/`), y los scripts que arman las tablas |
| `notebooks/` | 01 preparación de datos; 01b base de conocimiento; 02 línea base del clasificador (TF-IDF y regresión logística); 03 métricas por versión con intervalos de Wilson |
| `modelos/` | Línea base entrenada (`linea_base_tfidf_lr.joblib`) con sus metadatos |
| `documento/` | Partes en Markdown del documento final, script que las une y script que genera el Word en formato APA 7 |
| `docs/` | Página web estática (GitHub Pages) con el acceso al WhatsApp y la calculadora en el navegador |
| `diagramas/` | Fuente y PNG de las figuras del documento y del gráfico de resultados de la presentación |

## Pruebas locales

Requisitos: Python 3.10 o superior con `pip install -r requirements.txt`, y Node.js 18 o superior. Desde la raíz del repositorio:

```bash
python -m pytest -q calculadora/test_calculadora.py   # 55 pruebas
node calculadora/tool_jelou/test_paridad.js           # 51 casos idénticos a Python
node jelou/codigo/test_enmascarado.js                 # 26 de enmascarado y 19 de validación
python evaluacion/verificar_solapamiento.py           # ejemplos del Clasificador frente a los datos de evaluación
```

## Reproducir la evaluación

Las conversaciones con el bot se hacen en el Tester de Jelou siguiendo `evaluacion/PROTOCOLO_tester_jelou.md`, y no se pueden repetir sin una cuenta de Jelou. A partir de las conversaciones guardadas, estos comandos regeneran las tablas:

```bash
# archivo para los evaluadores (no dice qué versión es)
python evaluacion/preparar_calificacion.py --respuestas evaluacion/e2e_v2/respuestas_v2.jsonl \
  --salida evaluacion/e2e_v2/para_calificar_v2.md
# acuerdo entre evaluadores (kappa de Cohen)
python evaluacion/acuerdo_evaluadores.py --carpeta evaluacion/e2e_v2
# une respuestas y calificación final en datos/resultados.csv
python evaluacion/consolidar_resultados.py --respuestas evaluacion/e2e_v2/respuestas_v2.jsonl \
  --calificacion evaluacion/e2e_v2/calificacion_final.csv --version v2
# robustez ante el ruido
python evaluacion/ruido.py --entrada datos/banco_preguntas.csv --columna pregunta \
  --filtro conjunto=prueba --salida datos/banco_ruido.csv
python evaluacion/analizar_ruido.py --muestra evaluacion/muestra_ruido.csv \
  --ruidosas "evaluacion/ruido_v2/respuestas_*.jsonl" \
  --limpias evaluacion/e2e_v2/respuestas_v2.jsonl --salida datos/resultados_ruido.csv
# v1 frente a v2 en el conjunto de desarrollo
python evaluacion/comparar_desarrollo.py
# v2 frente a v3 en el conjunto de desarrollo
python evaluacion/comparar_desarrollo.py --versiones v2 v3
# comparación de modelos y regla de regresión de la v3
python evaluacion/v3/comparacion_modelos.py resumir
python evaluacion/v3/regla_regresion.py | tee evaluacion/v3/decision.txt
```

Los comandos de evaluadores, acuerdo y resultados se muestran con la v2; para la v3 se cambia la carpeta a `evaluacion/e2e_v3` y la versión a `v3`.

Después, `notebooks/03_metricas.ipynb` calcula las tablas 18 y 19 y la figura 14.

## Notebooks

Se corren en orden, en Google Colab o con `jupyter nbconvert --to notebook --execute`. La base cargada en Jelou salió de `01b_base_conocimiento.ipynb`. Como el panel del nodo acepta archivos de hasta 1 MB, el Código de Trabajo se dividió en `CT_1-349.md` y `CT_350-713.md`.

1. `01_preparacion_datos.ipynb`: lee las fuentes oficiales guardadas en `datos/fuentes/`, limpia, segmenta por artículo, genera los archivos `.md` para el Conocimiento de Jelou y divide las intenciones en `train.csv` y `test.csv` (StratifiedGroupKFold agrupado por pregunta original, semilla 42). Las fuentes no se incluyen en el repositorio; sin ellas, el notebook corre en modo demostración y sus números no se reportan.
2. `02_clasificador_base.ipynb`: entrena la línea base, la compara con el Clasificador de Jelou (`datos/clasificaciones_jelou.csv`) y guarda el modelo en `modelos/`.
3. `03_metricas.ipynb`: calcula las métricas de cada versión del bot a partir de `datos/resultados.csv` y la robustez a partir de `datos/resultados_ruido.csv` y `datos/resultados_ataques.csv`.

## Documento

```bash
sh documento/ensamblar.sh                 # une documento/partes/ en documento/entrega_final.md
python documento/construir_documento.py   # genera documento/BreteBot_Entrega_Final.docx
```

## Sobre los datos

`intenciones.csv` y `banco_preguntas.csv` partieron de borradores redactados con apoyo de IA (`datos/generar_borradores.py`), revisados por el equipo, y lo declaran en la columna `origen`. Las métricas miden el bot frente a preguntas plausibles, no frente a consultas reales: no hubo encuesta ni piloto con personas usuarias. Los datos no contienen información personal real; las cédulas, los teléfonos y los correos de las pruebas son ficticios.

## El bot en Jelou

El workflow «BreteBot» está en Jelou Brain Studio y publicado en el número de prueba de WhatsApp: Bienvenida → Enmascarar datos → Clasificador → Validar intención → Enrutador → Orientador, Calculista, derivación, fuera de dominio o aclaración. Tiene tres versiones; la publicada es la v3:

- **v1** (7 de noviembre de 2026): la construida con la especificación y el Conocimiento cargado.
- **v2** (13 de diciembre de 2026): el Orientador acepta las guías del MTSS, la CCSS y el INS como fuente y vuelve a buscar antes de abstenerse; el Calculista usa lo que la persona ya dijo, sin volver a pedirlo; el Orientador pasa a seguridad Medio. Además, tras un bloqueo de seguridad ya no aparece el mensaje de problema técnico.
- **v3** (13 de diciembre de 2026): el Clasificador separa la tarifa que fija la ley del monto de un caso y la falta propia de un derecho; el Orientador vuelve a buscar con los conceptos del Código antes de abstenerse; el Calculista aplica el período del aguinaldo y llama a la Tool aunque el monto sea cero. Se probó GPT-6 Luna en el desarrollo y se quedó GPT-5.6 Luna.

Cada cambio, con su motivo, su costo en el asistente de Jelou y su verificación, está en `jelou/registro_construccion_jelou.md`.

Uso académico.
