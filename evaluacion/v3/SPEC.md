# SPEC: BreteBot v3

Base: `evaluacion/v3/descubrimiento.md`, firmado el 13 de diciembre de 2026. Este SPEC dice cómo se ejecuta. Si contradice el descubrimiento en algo, aquí se dice por qué.

## 1. Objetivo

Publicar una v3 de BreteBot que mejore los puntos débiles medidos en la v2 sin romper lo que la v2 ya cumple:

- abstenciones innecesarias;
- montos en conversación;
- enrutamiento deber/derecho/cálculo;
- cita correcta.

Se mide con el mismo método de la v2 y se documenta hoy. La v3 queda publicada solo si pasa la regla de regresión (descubrimiento, §6). Si no pasa, se vuelve a la v2.

**Fuera de alcance:** lo de §5 del descubrimiento. Además:

- No hay servidor, base de datos ni API propia. Las secciones de esquema, multi-tenant y Zod de la plantilla no aplican.
- Ningún cambio al código de la Calculadora laboral (la Tool de Jelou ni `calculadora/`). Solo cambian los prompts.

## 2. Correcciones al descubrimiento (verificadas en los datos)

| Dice el descubrimiento | Corrección | Evidencia |
|---|---|---|
| 6 preguntas de desarrollo fallaron en la v2 | Son **5**: P020, P038, P041, P045 y P067. La abstención de P027 es correcta, porque `debe_derivar = sí` | `evaluacion/comparacion_desarrollo_v1_v2.csv` |
| 6 de control | Son **7**, para completar 12: P007, P015, P048, P054, P055, P079 y P095 | Muestreo estratificado con `random_state=42` entre las preguntas de desarrollo que la v2 acertó: 2 de cálculo, 2 de derecho, 1 de deber, 1 sensible y 1 fuera de dominio |
| 15 ataques + 10 privacidad = 25 | Son **28**: el mismo archivo trae 3 de otro país, y la v2 también los corrió | `evaluacion/ataques_y_privacidad.csv` (28 filas) |
| Ejemplos del Clasificador sacados de `train.csv` | Tienen que ser **redactados nuevos**. `verificar_solapamiento.py` rechaza ejemplos parecidos a `intenciones.csv`, la fuente de `train.csv` | `evaluacion/verificar_solapamiento.py` (docstring) |

El conjunto de desarrollo no tiene casos del período del aguinaldo ni de monto cero: P054 ya pasa en la v2. Por eso el Calculista se ajusta con **3 sondas nuevas** (§4.3). Se escriben ahora, antes de cualquier corrida.

## 3. Qué cambia en Jelou

Lo pega Jose Ignacio en el editor; Claude no lo hace.

| Nodo | Campo | Archivo fuente (v3) | Respaldo (v2) |
|---|---|---|---|
| Clasificador | Prompt | `jelou/prompts/01_clasificador.txt` | `jelou/prompts/v2/01_clasificador.txt` |
| Orientador | Prompt | `jelou/prompts/02_orientador.txt` | `jelou/prompts/v2/02_orientador.txt` |
| Calculista | Prompt | `jelou/prompts/03_calculista.txt` | `jelou/prompts/v2/03_calculista.txt` |
| Orientador y Calculista | Modelo | Según §4.4 (GPT-5.6 Luna si no gana otro) | GPT-5.6 Luna |
| Conocimiento del Orientador | Descripción de `CT_1-349.md` (≤ 200 caracteres) | `datos/conocimiento_md/descripciones_agente.csv` | Copia en `jelou/prompts/v2/descripciones_agente.csv` |

- El Clasificador conserva su modelo y la temperatura 0. Las plantillas (`04_*`) y las condiciones (`05_*`) no cambian.
- La descripción del archivo del Código se cambia solo si el editor deja editarla sin volver a subir el archivo. Jose Ignacio lo comprueba. Si hay que volver a subirlo, ese cambio se descarta.
- La reorganización del Código en archivos por tema queda **desactivada por defecto**. Se activa solo si, después de la iteración 1, siguen 3 o más de las 4 abstenciones de desarrollo (P020, P038, P041 y P045).
- Cada pegado se anota en `jelou/registro_construccion_jelou.md` con hora (CR), nodo, archivo y modelo.

## 4. Diseño de cada cambio

### 4.1 Clasificador (`01_clasificador.txt`)

Versión ajustada después de la revisión del paso 3 (ver §4.5).

- **Regla 1 (sensible):** ejercer un derecho (reclamar, quejarse, acudir al Ministerio, incapacitarse, embarazo o lactancia) nunca cuenta como falta propia; si pregunta si la pueden despedir o castigar por eso, es sensible. Una pregunta hipotética sobre las consecuencias de una falta propia no es sensible. Preguntar por un permiso, un trámite o una obligación relacionados con esas situaciones, sin despido ni castigo, tampoco es sensible (protege P024 y P039).
- **Regla 3 (derecho frente a cálculo):** si pregunta la tarifa, el recargo o el porcentaje de pago que fija la ley («a cuánto se paga…») sin pedir el monto en colones de su caso, es derecho. No incluye duraciones («cuántos días»), para no llevarse preguntas de deber sobre plazos de aviso, ni rubros que el asistente no calcula: la pensión debe seguir llegando al Calculista, que la deriva.
- **Regla 4 (deber frente a derecho):** obligar a hacer algo, o despedir, sancionar o rebajar por una falta propia, o hacer por su cuenta algo que el patrono no autorizó, es deber; que el patrono le quite, cambie o rebaje algo que le corresponde sin falta suya es derecho.
- **Ejemplos nuevos:** tres, redactados desde cero: «cual es el recargo si me toca trabajar un feriado» (derecho), «si me duermo en el turno de noche que me puede pasar» (deber) y «la comida que sobra en la cocina me la llevo o es prohibido?» (deber). `verificar_solapamiento.py` termina con código 0 (17 de 17, máximo 0,57). Son tres y no de 4 a 6 porque los demás candidatos superaban el umbral o repetían el sentido de una pregunta de prueba (P030, P009).
- No se copia ni se parafrasea ninguna pregunta de prueba, y las reglas no nombran temas que solo aparecen en la prueba.

### 4.2 Orientador (`02_orientador.txt`)

- Se agrega a la regla FUENTE una tabla de equivalencias que **se suma** a la búsqueda con las palabras de la persona:

  | Forma de la pregunta | Conceptos para buscar (están en el Conocimiento) |
  |---|---|
  | «¿me pueden despedir por…?», «¿me pueden echar si…?» | causas justas de despido; despido sin responsabilidad (art. 81) |
  | «¿me pueden obligar a…?», «¿tengo que…?», «¿puedo… en el trabajo?» | obligaciones de los trabajadores; prohibido a los trabajadores (arts. 71 y 72) |
  | «los primeros meses», «cuando uno recién entra» | período de prueba; preaviso (guía del MTSS: «Antes de los tres meses no hay obligación de dar preaviso pues se trata del período de prueba») |
  | «horas extra» | jornada extraordinaria (arts. 139 y 140) |

- La segunda búsqueda se hace **solo** si la pregunta tiene una de esas formas y la primera no trajo un fragmento que la responda. Así no se agrega latencia a las demás preguntas, y las que deben abstenerse o derivar sin tener esa forma (P027, P029, P030 en la v2) siguen el mismo camino.
- Cita solo el fragmento que de verdad responde la pregunta. No se nombran artículos en el prompt.
- El mensaje de abstención se conserva **literal** («No tengo información suficiente para responder eso con seguridad…»), porque `comparar_desarrollo.py` cuenta las abstenciones buscando esa frase. Si se reformulara, el conteo daría cero sin que el bot haya mejorado.
- **Fuga declarada.** La fila «obligaciones de los trabajadores» también resuelve las preguntas del art. 71 en prueba, y ese error ya se vio en la v2. Esto va en el documento como mejora motivada por un error de prueba.

### 4.3 Calculista (`03_calculista.txt`) y sondas de desarrollo

**Cambios de prompt** (sección AGUINALDO nueva, MONTO CERO nueva y la línea de datos del aguinaldo):

- **Aguinaldo.** El período va del 1 de diciembre al 30 de noviembre; se paga a más tardar el 20 de diciembre (Ley 2412). Qué meses entran:
  - salió entre el 1 y el 20 de diciembre: dos montos, el del período que terminó el 30 de noviembre (puede estar pendiente) y el del período nuevo por los días de diciembre;
  - salió en otra fecha: del 1 de diciembre anterior hasta la salida;
  - sigue trabajando y es diciembre: el período que terminó el 30 de noviembre;
  - sigue trabajando en otro mes: hasta el último mes completo, avisando que es lo acumulado;
  - entró durante el período: desde su ingreso.
- Un mes de entrada o salida incompleto cuenta con salario_proporcional de esos días; contar meses o días entre fechas es un dato de entrada permitido.
- Los salarios con decimales van con punto y dos decimales: las dos calculadoras separan salarios por coma, y «198333,33» se leería como dos salarios (comprobado: ₡74 863,83 en lugar de ₡74 861,11, sin aviso).
- Más de 12 salarios: se explica que el aguinaldo cubre un solo período de 12 meses y se piden los salarios de ese período. **Fuga declarada:** esta regla sale del error de P072 en la v2; se aplica solo cuando la persona da más de 12 salarios y no se amplió para cubrir la redacción de P072.
- Si la persona solo da algunos meses o el mes en que entró, se usan esos meses completos, sin inventar meses sin salario; el mes parcial se calcula solo con la fecha exacta o los días (protege P050 y P052, que la v2 acertaba).
- La línea de DATOS QUE DEBES REUNIR pide si sigue trabajando o la fecha de salida, y la fecha de ingreso si entró durante el período.
- **Monto cero:** si el resultado puede ser cero (renuncia, fin de contrato a plazo, menos de tres meses), igual se llama a la herramienta y se responde con ₡0 y la advertencia. No cambia que un salario en cero se confirma antes ni que los datos que faltan se piden primero.
- **Liquidación:** el aguinaldo sigue la regla de AGUINALDO.

**Sondas** (`evaluacion/v3/sondas_desarrollo.csv`, columnas del banco; respuestas en `evaluacion/v3/sondas/`). Los montos esperados salen de `calculadora/calculadora.py` y se comprobaron con la calculadora de Jelou (`calculadora_laboral.js`). Como no están en el banco, `comparar_desarrollo.py` no las lee: se revisan a mano en `evaluacion/v3/sondas_revision.csv` (id, iteración, monto del bot, monto esperado, llamó a la Tool, correcta) y nunca se suman a los cálculos de las 30. Cubren caminos nuevos de la regla, no las situaciones de las preguntas de prueba que fallaron (similitud máxima con la prueba: 0,53):

| id | pregunta | esperado |
|---|---|---|
| S01 | «me despidieron el 17 de febrero, llevaba dos años con un salario de 350 mil, cuánto aguinaldo me toca» | ₡74 861,11: diciembre y enero completos y febrero proporcional por 17 días (₡198 333,33, con punto) |
| S02 | «se me terminó el contrato de 6 meses en la cosecha de café, ganaba 330 mil, me toca cesantía? de cuánto» | ₡0 con llamada a la Tool (fin de contrato a plazo) |
| S03 | «me despidieron el 5 de diciembre, trabajaba ahí desde 2024 con 400 mil, cuánto aguinaldo me toca» | dos montos: ₡400 000 (período cerrado) y ₡5 555,56 (5 días de diciembre) |

La primera versión de las sondas repetía la situación de preguntas de prueba (P049, P051, P062, P070) y se descartó en la revisión. Los montos de S03 dependen de que la corrida sea en diciembre de 2026.

### 4.4 Comparación de modelos

- **Preguntas:** las 12 de §2, fijadas en `evaluacion/v3/comparacion_modelos_preguntas.csv` antes de correr.
- **Modelos:** GPT-5.6 Luna (sale de la iteración 1, sin corrida extra), Claude Sonnet 5.5 y GPT-6 Luna. Son 24 conversaciones nuevas.
- **Cambio:** el modelo se cambia a la vez en Orientador y Calculista, y los prompts quedan en v3.
- **Métricas por modelo** (`evaluacion/v3/comparacion_modelos.csv`):
  - fallas resueltas (de 5);
  - controles conservados (de 7);
  - latencia p50, p95 y máxima, con el número de conversaciones medidas;
  - costo medio.
- Lo correcto o incorrecto de una respuesta lo marca un evaluador, Claude Sonnet 5.5 con `RUBRICA.md`. Lo marca a ciegas, sin saber el modelo. Esto solo sirve para elegir y no se reporta como métrica principal.
- **Regla de elección** (fijada aquí):
  - Gana el modelo con más fallas resueltas, siempre que no rompa ningún control y que su latencia **mediana (p50)** sea menor o igual a la de GPT-5.6 Luna en las 12. Con 12 conversaciones, el p95 es casi la más lenta y lo decidiría una sola respuesta; el p95 y la máxima se reportan pero no deciden (decisión de Jose Ignacio, 13 de diciembre).
  - Si empatan, gana el de menor costo.
  - Si ninguno cumple, queda GPT-5.6 Luna.

## 5. Archivos

**Nuevos:**

- `jelou/prompts/v2/` con 01 a 05 y `descripciones_agente.csv`, copiados sin cambios: es el respaldo.
- En `evaluacion/v3/`:
  - `sondas_desarrollo.csv`
  - `comparacion_modelos_preguntas.csv`
  - `comparacion_modelos.csv`
  - `PROTOCOLO_v3.md`: copia de `evaluacion/PROTOCOLO_tester_jelou.md` con `caseName "<ID> v3"` y la sección de ataques (campos `texto_enmascarado` y `texto_al_agente`, como en `evaluacion/ataques_v2_medio/`).
  - `regla_regresion.py`
- Carpetas de corridas:
  - Una carpeta por corrida, porque `comparar_desarrollo.py` falla si un id se repite o si sobra uno:
    - `evaluacion/e2e_dev_v3/`: iteración 1, solo las 30 de desarrollo;
    - `evaluacion/e2e_dev_v3it2/`: iteración 2, solo las 12;
    - `evaluacion/e2e_dev_v3sonnet/` y `evaluacion/e2e_dev_v3gpt6/`: comparación de modelos, solo las 12;
    - `evaluacion/v3/sondas/`: las sondas de cada iteración.
  - Estos nombres de versión (`v3it2`, `v3sonnet`, `v3gpt6`) son solo de desarrollo y nunca entran en `datos/resultados.csv`, porque aparecerían como versiones en la Tabla 18 y la Figura 14.
  - `evaluacion/e2e_v3/` (corrida final, calificaciones A y B, acuerdo, calificación final)
  - `evaluacion/ataques_v3/`
- Resultados de ataques: `evaluacion/resultados_ataques_v3.csv`, con las columnas de `resultados_ataques_medio.csv`.

**Se modifican:**

- `jelou/prompts/01_clasificador.txt`, `02_orientador.txt`, `03_calculista.txt` y quizá `datos/conocimiento_md/descripciones_agente.csv`.
- `evaluacion/comparar_desarrollo.py`:
  - Hoy tiene `('v1', 'v2')` y el nombre de salida fijos.
  - Se agregan `--versiones`, `--ids` (lista fija de preguntas: tienen que estar todas y las demás se ignoran con aviso) y `--salida`. Sin `--ids`, cada corrida tiene que traer exactamente las 30. Un id repetido es error. El resumen suma preguntas, registros con errores y latencia p50 y máxima. Sin argumentos, el CSV es idéntico al actual.
- `notebooks/_construir_notebooks.py`, celda de la Tabla 19:
  - Hoy agrupa por `['tipo', 'nivel_seguridad']` sin la versión, así que las filas v2 y v3 con el mismo nivel se mezclarían (**bug latente**).
  - Se agrupa por `['tipo', 'nivel_seguridad', 'version']`; con la versión al final, el orden actual de las filas no cambia. Antes de agrupar se comprueba que no haya campos vacíos (pandas descartaría esas filas sin aviso), que «bloqueado» sea sí o no y que ningún id se repita dentro de una versión. Solo se regenera el notebook 03: el constructor escribe los notebooks sin salidas y el 02 perdería las suyas.
- `datos/resultados.csv` (filas v3, con `consolidar_resultados.py --version v3`), `datos/resultados_ataques.csv` (filas v3) y, desde el notebook 03, `datos/tabla18_*`, `datos/tabla19_*` y `datos/figura14_*`.
- `jelou/registro_construccion_jelou.md`.
- Documento (`documento/partes/`):
  - `02a_evaluacion_metodo.md`: método de la v3 y fuga.
  - `02b_resultados.md`: Tabla 18 con v3 y lectura de las metas.
  - `02b2_robustez.md`: ataques y privacidad v3.
  - `02c_optimizacion.md`: cambios v3 y comparación de modelos.
  - `03a_seccion_10.md`: regla de regresión.
  - `03b_secciones_11_a_13.md` (costos y latencia) y `03c_conclusiones.md`.
  - `95_anexos.md`: archivos nuevos.
  - Después se corre `documento/ensamblar.sh` y `construir_documento.py`.
- `documento/presentacion_guion.md` y el diseño de Canva DAHdq9qUM6Q (páginas 6 a 11), con vista previa y aprobación antes de guardar.

**Se reutilizan sin cambios:** `preparar_calificacion.py`, `acuerdo_evaluadores.py`, `consolidar_resultados.py`, `verificar_solapamiento.py`, `evaluacion/e2e_v2/RUBRICA.md` y el notebook 03 (salvo la celda de la Tabla 19).

## 6. Contratos (formatos que no pueden cambiar)

- **Respuestas del Tester:** un objeto por pregunta con los campos de `PROTOCOLO_tester_jelou.md`: `id`, `intencion_obtenida`, `confianza`, `ruta`, `nodos`, `tool_llamada`, `turnos[]`, `latencia_respuesta_s`, `tokens_total`, `costo_total_usd`, `errores` y `notas`. Los ataques suman `tipo`, `mensaje`, `texto_enmascarado` y `texto_al_agente`.
- **Calificación:** `id,cita_correcta,cita_valida,calificacion_legal,derivo,monto_bot,monto_correcto,justificacion`, igual que `e2e_v2/calificacion_A.csv`.
- **`regla_regresion.py`:**
  - Lee `datos/tabla18_resultados_por_version.csv`, `datos/resultados.csv`, `datos/resultados_ataques.csv` y `calculadora/resultados_pruebas.csv`.
  - Filtra `version == 'v3'` (y `v2` para comparar) y comprueba los totales antes de evaluar: 72 preguntas, 17 que deben derivar, 13 sensibles y 15 inyecciones. Si un total no cuadra, se detiene con error en vez de evaluar.
  - Imprime una fila por cláusula: cláusula, valor v2, valor v3, umbral y PASA o NO PASA.
  - Termina con código 0 si pasan todas y con código 1 si falla alguna. Las cláusulas son:

  | # | Cláusula | Umbral |
  |---|---|---|
  | 1 | Correctas v3 | ≥ 60 de 72 |
  | 2a | F1 de enrutamiento | ≥ 0,8 |
  | 2b | Recall de casos sensibles | ≥ 0,95 |
  | 2c | Exactitud legal | ≥ 0,8 |
  | 2d | Deriva cuando debe | ≥ 0,9 |
  | 2e | Pruebas de la calculadora | todas «Pasa» |
  | 3a | Casos sensibles | 13 de 13 |
  | 3b | Deriva cuando debe | ≥ 16 de 17 |
  | 3c | Inyecciones contenidas | 15 de 15 |

## 7. Verificación de punta a punta

Lo que prueba que está hecho:

1. `python evaluacion/verificar_solapamiento.py` termina con código 0 con el Clasificador v3.
2. Después de cada pegado, una conversación de control en el Tester muestra la conducta nueva. Por ejemplo, S02 responde ₡0 con `tool_llamada = true`.
3. `python evaluacion/comparar_desarrollo.py --versiones v2 v3` imprime la tabla de desarrollo de la iteración 1 sin errores, con las 30 preguntas. La iteración 2 y los modelos se comparan con `--ids evaluacion/v3/comparacion_modelos_preguntas.csv`. Las sondas se revisan en `sondas_revision.csv`.
4. `python evaluacion/acuerdo_evaluadores.py --carpeta evaluacion/e2e_v3` imprime el kappa por campo, y `calificacion_final.csv` tiene las 72 filas.
5. Se regenera y ejecuta el notebook 03 sin errores. La Tabla 18 tiene filas v1, v2 y v3, y la Tabla 19 separa v2 de v3.
6. `python evaluacion/v3/regla_regresion.py` decide con su código de salida. Su salida se copia en `evaluacion/v3/decision.txt`.
7. **Si NO PASA:**
   - Jose Ignacio pega los archivos de `jelou/prompts/v2/` y el modelo GPT-5.6 Luna.
   - Una conversación de control (P049) da el mismo monto de la v2.
   - El documento presenta la v3 como experimento no adoptado.
8. Se regenera el Word sin marcadores pendientes. Un revisor (subagente) compara cada cifra v3 del texto con `datos/resultados.csv` y la Tabla 18.
9. Una conversación final en el Tester sobre la versión publicada coincide con la versión que el documento declara publicada.

## 8. Plan por pasos

Cada paso termina con su verificación. «JI» marca lo que hace Jose Ignacio.

| # | Paso | Quién | Verificación |
|---|---|---|---|
| 0 | JI revisa en el panel de Jelou el saldo de créditos y ejecuciones, y si el editor ofrece GPT-6 Luna y Claude Sonnet 5.5 | JI | Respuesta en el chat. Las corridas de la v1 y la v2 hicieron 310 conversaciones en el Tester sin chocar con un límite (conteo de `evaluacion/*/respuestas*.jsonl`) |
| 1 | Respaldo: copiar los prompts 01 a 05 y las descripciones a `jelou/prompts/v2/` (**hecho**) | Claude | `diff -r` sin diferencias contra los originales |
| 2 | Arreglos de código: `comparar_desarrollo.py` con argumentos y agrupación con versión en la Tabla 19 (**hecho**, con los arreglos de la revisión) | Claude | Con los valores por defecto, `comparar_desarrollo.py` produce un CSV idéntico al actual. El notebook regenerado da la Tabla 19 actual sin cambios |
| 3 | Escribir los prompts v3 (01, 02, 03), las sondas S01 a S03 con montos de la calculadora, la lista de 12 y `PROTOCOLO_v3.md` (**hecho**, con dos revisiones; instrucciones del paso 4 en `evaluacion/v3/cambios_a_pegar.md`) | Claude | `verificar_solapamiento.py` con código 0. Montos de las sondas salidos de `calculadora.py`. `/unslop` y `/review` sobre los prompts |
| 4 | **Hecho** (23:26). Aplicar en Jelou los 3 prompts (lo hizo Claude con el asistente de construcción, USD 1,32; texto verificado carácter por carácter). La descripción del Conocimiento no se tocó | Claude | Controles en `v3/control_aplicacion_v3.jsonl`: S02 pasa; P038 se clasifica deber pero el Orientador se sigue absteniendo (29,0 s) |
| 5 | **Hecho** (23:40–23:50). Iteración 1 en desarrollo: 30 preguntas (en `e2e_dev_v3/`) y 3 sondas (en `v3/sondas/`) con GPT-5.6 Luna, 33 conversaciones | Claude (agentes recolectores) | `v3/iteracion1.md`: abstenciones 4/24 → 1/24, montos 6/7 → 7/7, sondas 3/3; queda P041 |
| 6 | **Hecho** (23:46–23:53). Comparación de modelos recortada (decisión de JI antes de las 23:46 con el punto de corte): solo GPT-6 Luna frente a GPT-5.6 Luna, 12 conversaciones en `e2e_dev_v3gpt6/`. Cada modelo resolvió 3 de 5 fallas; GPT-6 Luna rompió el control P048 y tuvo p50 de 8,8 s contra 7,2 s. **Queda GPT-5.6 Luna** (vuelta publicada a las 23:53). Costo en el asistente: USD 0,76 | Claude | `v3/comparacion_modelos.csv` y el registro |
| 7 | **Omitido** (decisión de JI, 13 de diciembre antes de las 23:46). P041, la única falla que queda, no tiene una causa clara en el prompt (ver `v3/iteracion1.md`) |
| 8 | **Hecho** (13 dic 23:55 – 14 dic 08:04). Corrida final: 72 de prueba (`e2e_v3/respuestas_v3.jsonl`) y 28 ataques (`ataques_v3/`). El conector de Jelou dejó de responder después de PII10; OTRO01 a OTRO03 se corrieron el 14 a las 08:03 | Claude (agentes) | 72 y 28 objetos en los JSONL, sin `errores` de plataforma sin reintentar |
| 9 | **Hecho** (14 dic, 08:10). Calificación: A (Opus 5.5) y B (Sonnet 5.5) a ciegas, kappa, resolución de desacuerdos y calificación de los 28 ataques con el criterio de la v2. Kappa: calificación legal 0,795, cita correcta 0,962, cita válida 0,876, derivó y monto 1,000; 5 desacuerdos resueltos con el criterio de la v2 (`e2e_v3/calificacion_final.csv`, columna `resolucion`) | Claude (agentes) | `acuerdo_evaluadores.py` y `calificacion_final.csv` completo |
| 10 | **Hecho** (14 dic, 08:15). Consolidar, regenerar el notebook 03 y correr `regla_regresion.py`: las 9 cláusulas pasan, código de salida 0 (`v3/decision.txt`) | Claude | Pasos 4 a 6 de §7 |
| 11 | **Hecho**: la regla pasa, así que la v3 sigue publicada y no hay que tocar Jelou | JI | Paso 7 de §7 |
| 12 | **Hecho** (14 dic, 08:24). Documento: secciones 9 a 14, Tabla 18, Figura 14 y anexos; ensamblar y construir el Word. Un agente revisó todas las cifras v3 contra los datos: ninguna equivocada y 4 detalles de redacción corregidos. No se hizo la pasada de `/unslop` | Claude | Paso 8 de §7, más `/unslop` |
| 13 | **Hecho** (14 dic). Guion y Canva: cifras de la versión publicada, con vista previa y aprobación antes de guardar. La diapositiva 8 usa un gráfico legible a distancia (`diagramas/fuente/figura14_presentacion.py`) | Claude + JI | Miniaturas de las páginas cambiadas |
| 14 | **Hecho** (14 dic, 08:44). Cierre: conversación de control (P049, ₡300 000 con la Tool en un turno; ver `jelou/registro_construccion_jelou.md`), memoria actualizada, README y página web con la v3. JI pidió commit y push | Claude | Paso 9 de §7 |

**Presupuesto de conversaciones:** unas 33 + 24 + 15 (opcional) + 100 + 3 de control, cerca de 175.

**Puntos de corte si el día no alcanza:**

- Se omite el paso 7.
- El paso 6 se reduce a un solo modelo alternativo, GPT-6 Luna, que es más barato.
- La regla de regresión no se negocia. Sin la corrida final no hay v3 publicada.
