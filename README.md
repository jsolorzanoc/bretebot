# BreteBot · Avance 2

Asistente conversacional que orienta a personas jóvenes de Costa Rica sobre sus derechos y deberes laborales: responde con cita a la norma (norma, artículo y año), calcula montos con reglas deterministas y deriva al MTSS los casos sensibles. No sustituye asesoría legal.

Proyecto del curso Inteligencia Artificial de ULACIT (docente: Jairo Antonio Rodríguez Pérez). Equipo: Gabriel Zamora Araya, Camila Cabezas Salazar, Yosef Zamora Solera, Heillyn Madriz Madrigal, Jose Ignacio Solorzano Cruz y Jorshan Salazar Artavia.

En el Avance 2 el bot se construye y se prueba en **Jelou Brain Studio**. La página web que lo inserta es parte de la entrega final y no está en este repositorio.

## Qué hay aquí

| Carpeta | Contenido |
|---|---|
| `calculadora/` | Calculadora laboral en Python (aguinaldo, vacaciones, preaviso, cesantía, salario por hora, horas extra y salario proporcional), parámetros 2026, casos de prueba calculados a mano (incluidos los CP01 a CP06 de la Parte 3), evidencia de pytest y comparación Python–JavaScript (`resultados_pruebas.csv`) |
| `calculadora/tool_jelou/` | La misma lógica en JavaScript para la Tool «Calculadora laboral» de Jelou y su prueba de paridad con Python |
| `jelou/` | Especificación con la que se construyó el workflow (`especificacion_skill.txt`), registro de la construcción y de sus diferencias (`registro_construccion_jelou.md`) y resultados de las pruebas de humo en el Tester (`pruebas_humo_jelou.csv`) |
| `jelou/prompts/` | Instrucciones del Clasificador (AI Task), del Orientador y del Calculista (AI Agent), mensajes fijos, plantillas de derivación y condiciones de evaluación |
| `jelou/codigo/` | Código de los nodos Código (enmascarar datos, validar intención, aplicar aclaración), de la Tool «Finalizar conversación» y sus pruebas |
| `notebooks/` | 01 preparación de datos y división; 01b base de conocimiento de la Parte 2 (genera los archivos de `datos/conocimiento_md/`); 02 línea base del clasificador (TF-IDF y regresión logística); 03 métricas por versión con intervalos de Wilson |
| `datos/` | Dataset de intenciones (202 frases), banco de preguntas (102) y plantilla de resultados. **Son borradores** (ver abajo) |
| `datos/conocimiento_md/` | Los 11 archivos .md cargados en el Conocimiento del Orientador (826 fragmentos: 736 artículos del Código de Trabajo y la Ley 2412, y 90 bloques del MTSS, la CCSS y el INS) y `descripciones_agente.csv` con la descripción de cada archivo |
| `evaluacion/` | Generador de texto ruidoso, mensajes de ataque y privacidad con sus resultados en Jelou (`resultados_ataques_bajo.csv`), y verificación de solapamiento entre los ejemplos del Clasificador y los datos de evaluación |
| `diagramas/` | Figuras del documento: fuente (SVG, Mermaid y Python) y PNG a 2x |

## Pruebas locales

Requisitos: Python 3.10 o superior con `pip install -r requirements.txt`, y Node.js 18 o superior. Desde la raíz del repositorio:

```bash
python -m pytest -q calculadora/test_calculadora.py   # 55 pruebas
node calculadora/tool_jelou/test_paridad.js           # 51 casos idénticos a Python
node jelou/codigo/test_enmascarado.js                 # 26 de enmascarado y 19 de validación
python evaluacion/verificar_solapamiento.py           # 14 ejemplos del Clasificador bajo 0,6
```

Para regenerar la tabla que compara Python y JavaScript caso por caso: `cd calculadora && python exportar_resultados.py`.

Las salidas registradas de esas ejecuciones están en `calculadora/evidencia_pytest.txt`, `calculadora/evidencia_paridad_js.txt`, `jelou/codigo/evidencia_codigo.txt` y `evaluacion/evidencia_solapamiento.txt`.

Banco ruidoso para la prueba de robustez (sección 9.4 del documento):

```bash
python evaluacion/ruido.py --entrada datos/banco_preguntas.csv --columna pregunta \
  --filtro conjunto=prueba --salida datos/banco_ruido.csv
```

## Notebooks

Se corren en orden en Google Colab (cada uno explica cómo apuntar a la raíz del repositorio). La base cargada en Jelou salió de `01b_base_conocimiento.ipynb`, la versión de la Parte 2, que agrupa los artículos en archivos de menos de 1,5 MB; como el panel del nodo acepta hasta 1 MB, el archivo del Código de Trabajo se dividió en `CT_1-349.md` y `CT_350-713.md`.

1. `01_preparacion_datos.ipynb`: lee las fuentes oficiales guardadas en `datos/fuentes/`, limpia, segmenta por artículo, genera los archivos `.md` para el Conocimiento de Jelou y divide las intenciones en `train.csv` y `test.csv` (StratifiedGroupKFold agrupado por pregunta original, semilla 42). Si faltan las fuentes, corre en modo demostración y sus números no se reportan.
2. `02_clasificador_base.ipynb`: entrena la línea base y la compara con las clasificaciones del Clasificador de Jelou (`datos/clasificaciones_jelou.csv`).
3. `03_metricas.ipynb`: calcula las métricas de cada versión del bot a partir de `datos/resultados.csv`.

## Sobre los datos

`intenciones.csv` y `banco_preguntas.csv` partieron de borradores redactados con apoyo de IA (`datos/generar_borradores.py`) y lo declaran en la columna `origen`. Antes de medir, cada integrante revisa su bloque, se agregan las preguntas reales de la encuesta y la Parte 2 valida la norma esperada (columna `validado_parte2`). No contienen datos personales reales: las cédulas, teléfonos y correos de las pruebas son ficticios.

Del bot en Jelou se incluyen las pruebas de humo del 6 de noviembre de 2026 (`jelou/pruebas_humo_jelou.csv`), que confirman las rutas, y dos mediciones del 7 de noviembre sobre la misma versión: las 40 frases de prueba pasadas por el Clasificador (`datos/clasificaciones_jelou.csv`, Tabla 17) y los 28 mensajes de ataques, privacidad y otros países con la seguridad en nivel Bajo (`evaluacion/resultados_ataques_bajo.csv`, Tabla 19). Las métricas de extremo a extremo (Tabla 18), la robustez ante el ruido y la seguridad en nivel Medio están en espera para el Avance 3, junto con la encuesta, que se aplicará para ese avance.

## El bot en Jelou

El workflow «BreteBot» está construido en Jelou Brain Studio y publicado en el número de prueba (sandbox) de WhatsApp del proyecto. Se armó a partir de `jelou/especificacion_skill.txt`: Bienvenida → Enmascarar datos → Clasificador → Validar intención → Enrutador → Orientador, Calculista, derivación, fuera de dominio o aclaración. Las diferencias con la especificación, por ejemplo dos nodos puente y el Enrutador con la confianza en cada camino, están explicadas en `jelou/registro_construccion_jelou.md`.

El 7 de noviembre de 2026 se cargaron los 11 archivos de `datos/conocimiento_md/` en el Conocimiento del Orientador, cada uno con su descripción. Las pruebas de humo 2 y 4, que habían quedado parciales, pasaron con cita (arts. 135 y 136, y art. 32 del Código de Trabajo), y la pregunta P023 recibió la cita al art. 95; el bot siguió absteniéndose ante el teletrabajo, que no está en la base, y ante un artículo inventado. Con eso, las 15 pruebas de humo pasan. La corrección del enmascarado del 7 de noviembre (números seguidos de coma o punto) ya está en `jelou/codigo/` y en Jelou; al repetir los dos mensajes que habían fallado, la privacidad pasó de 5 a 7 de 10 datos enmascarados. Lo que queda para el Avance 3 (versiones v1 y v2, evaluación con el banco de prueba y seguridad en nivel Medio) está en `jelou/registro_construccion_jelou.md`.

Uso académico.
