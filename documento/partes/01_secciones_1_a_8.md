# 1. Introducción

Al incorporarse al mercado laboral, las personas jóvenes de Costa Rica deben entender el salario, la jornada, las vacaciones, el aguinaldo y el aseguramiento, con información oficial repartida entre normas e instituciones. En 2026, el desempleo de las personas de 15 a 24 años llegó a 18 %, casi el triple que el del resto de la población (El Financiero, 2026); el 38,2 % de las personas ocupadas tenía un empleo informal (Instituto Nacional de Estadística y Censos [INEC], 2026), y a inicios de 2025 una de cada tres personas jóvenes ocupadas trabajaba en la informalidad (Ministerio de Trabajo y Seguridad Social [MTSS], 2025b). BreteBot es un asistente conversacional que responde preguntas en lenguaje cotidiano y permite verificar la fuente de cada respuesta.

El Avance 1 planteó una arquitectura en Python con generación aumentada por recuperación (RAG, por sus siglas en inglés). Por acuerdo con el docente, el Avance 2 trasladó el agente a Jelou Brain Studio y conservó Python para preparar los datos, verificar los cálculos y evaluar. El diseño tiene tres rutas: orientación con cita a la norma, cálculo determinista y derivación al canal institucional, con abstención cuando la base no respalda una respuesta. El cambio de herramienta no reduce la parte de inteligencia artificial (IA): la concentra en componentes que se miden por separado.

Este documento consolida el Avance 2 y lo actualiza para la entrega final del 13 de diciembre de 2026; no hubo un Avance 3 separado. El agente tiene tres versiones, v1, v2 y v3; la v3, publicada la noche del 13 de diciembre, es la que atiende hoy (subsección 8.7). El agente se prueba en un número de WhatsApp de prueba al que también se llega desde una página web, y su código está en un repositorio público. La encuesta y el piloto con personas jóvenes no se realizaron, de modo que los datos de evaluación siguen siendo borradores redactados con apoyo de IA. Las secciones 2 a 8 presentan los objetivos, los roles, el refinamiento de la propuesta, la fundamentación, los datos, el diseño y la implementación; la sección 9 y las siguientes, la evaluación y comparación de v1, v2 y v3, el monitoreo, los riesgos, las limitaciones y las conclusiones.

# 2. Objetivos

## 2.1 Objetivo general

Desarrollar y evaluar un prototipo de BreteBot mediante un agente construido en Jelou Brain Studio que oriente a jóvenes trabajadores de Costa Rica, sustente sus respuestas en fuentes oficiales, ejecute cálculos verificables y derive las consultas sensibles a los canales pertinentes.

## 2.2 Objetivos específicos

- Preparar una base de conocimiento oficial con unidades por norma y artículo, vigencia y procedencia (sección 6).
- Configurar y demostrar las tres rutas del agente con casos reproducibles (sección 8).
- Implementar la calculadora determinista y verificar la Tool contra la referencia en Python, con la meta de aprobar el 100 % de los casos definidos (subsección 8.3).
- Evaluar el prototipo frente a metas predefinidas con un banco separado en desarrollo y prueba, y comparar v1 y v2 (sección 9).
- Integrar el agente en una página web con privacidad y límites, y validarlo con personas jóvenes (subsección 8.7).

Del último objetivo se cumplió la página web; la validación con personas jóvenes no se hizo, porque el piloto no se realizó.

# 3. Roles del equipo

::tabla Tabla 1 | Distribución del trabajo y evidencias
| Integrante | Rol y parte | Responsabilidades | Evidencia al cierre |
|---|---|---|---|
| Gabriel Zamora Araya | Coordinación · Parte 1 | Secciones 1 a 4 y riesgos; integración del informe | Estructura del documento y secciones 1 a 4 |
| Yosef Zamora Solera | Datos · Parte 2 | Fuentes, preparación, encuesta y validación de respuestas esperadas | Notebook 01b: 826 fragmentos en 11 archivos (Tabla 8). Encuesta no aplicada; normas esperadas sin validar |
| Jorshan Salazar Artavia | Fundamentación y cálculo · Parte 3 | Técnicas, herramientas y calculadora | Sección 5 y subsección 8.3; 55 de 55 pruebas y 51 de 51 casos de paridad |
| Camila Cabezas Salazar | Diseño · Parte 4 | Arquitectura, flujos, permisos y recursos | Figuras 1 y 3 a 6; Figura 4 actualizada con la página web |
| Jose Ignacio Solorzano Cruz | Implementación · Parte 5 | Configurar, publicar y documentar el agente en Jelou | Workflow publicado (6 de noviembre), Conocimiento cargado (7 de noviembre), 15 de 15 pruebas de humo y v2 (13 de diciembre) |
| Heillyn Madriz Madrigal | Evaluación · Parte 6 | Banco, evaluación y métricas | Banco de 102 preguntas, particiones, notebooks 02 y 03 y evaluación de v1 y v2 (sección 9) |

Nota. Estado al 13 de diciembre de 2026.

# 4. Refinamiento de la propuesta inicial

El Avance 1 definió el problema, la población, las fuentes oficiales, las cinco intenciones (derecho, deber, cálculo, caso sensible y fuera de dominio) y las tres rutas. El Avance 2 las llevó a un prototipo en Jelou, que el docente aprobó con dos condiciones: mostrar el chatbot bien probado en ese avance e integrarlo en una página web en la entrega final. La segunda se cumple con una página estática que lleva al número de WhatsApp del bot, porque el plan Free de Jelou admite un solo canal activo (subsección 8.7).

## 4.1 Trazabilidad con el enunciado

La Tabla 2 vincula cada requisito con su ubicación en este documento, su evidencia y el criterio de la rúbrica al que aporta.

::tabla Tabla 2 | Trazabilidad de los requisitos del enunciado
| Requisito | Ubicación | Evidencia | Criterio |
|---|---|---|---|
| Técnicas y algoritmos de IA | 5; Tablas 4 y 5 | Justificación, alternativas y plataforma | Fundamentación técnica |
| Adquisición, limpieza, preparación y división de datos | 6; Tablas 7 a 9; Figuras 1 y 2 | Inventario, notebooks y particiones | Documentación técnica |
| Entrenamiento, validación, evaluación y optimización | 5.2, 6.5 y 9 | Línea base guardada; comparación de v1 y v2 | Documentación y fundamentación técnica |
| Herramientas, librerías y entornos | 5.3; Tabla 6 | Inventario único | Fundamentación técnica |
| Flujo general de IA | 7.1; Figura 3 | Etapas de la ingesta al monitoreo | Diseño del flujo y modelo |
| Arquitectura, integraciones y permisos | 7.2 y 7.3; Figura 4; Tabla 10 | Componentes, frontera de confianza y accesos | Diseño del flujo y modelo |
| Funcionalidades, secuencia y operación | 7.4 y 7.5; Tabla 11; Figuras 5 y 6 | Rutas, secuencia y ciclo de mejora | Diseño del flujo y modelo |
| Recursos y almacenamiento | 7.6; Tabla 12 | Entornos y límites del plan | Documentación técnica |
| Desempeño, robustez y confiabilidad | 9 | Métricas por versión, ruido, ataques y privacidad | Documentación técnica |
| Código, scripts y notebooks | 6, 8.3 y 9 | Repositorio público con pruebas | Evidencias de implementación |
| Prototipo funcional | 8; Tablas 13 a 15; Figuras 7 a 12 | Rutas probadas, capturas y versiones | Evidencias de implementación |
| Integración web | 8.7 | Página en GitHub Pages | Condición del docente |

Nota. Elaboración propia con base en el enunciado y la rúbrica del Avance 2, con los nombres de los criterios abreviados, y en la condición del docente para la entrega final. La ubicación indica secciones de este documento.

## 4.2 Cambios de arquitectura

La Tabla 3 compara el Avance 1 con el diseño final. El diseño lógico no cambió desde el Avance 2: el Clasificador decide la ruta, solo el Orientador lee el Conocimiento y solo la Tool hace cuentas.

::tabla Tabla 3 | Cambios técnicos respecto del Avance 1
| Componente | Avance 1 | Diseño final y justificación |
|---|---|---|
| Orquestación | Python y LlamaIndex | Skill de Brain Studio, con rutas y canal de prueba listos; parte del control queda en la plataforma |
| Recuperación | BM25, E5, fusión por rango recíproco y reordenamiento | Conocimiento de Jelou con fragmentos por artículo; su ranking no es visible y se mide por resultado |
| Clasificación | SetFit con TF-IDF como base | LLM en un nodo AI Task; TF-IDF con regresión logística como línea base guardada |
| Generación | Gemini Flash-Lite o modelo local | GPT-5.6 Luna, con Gemini 3.6 Flash de respaldo en los agentes |
| Cálculo | Calculadora en Python | Referencia en Python y Tool en JavaScript con la misma lógica, ampliada a tres cálculos |
| Seguridad y privacidad | Filtros y enmascaramiento propios | Enmascarado propio, nivel de seguridad de los agentes (Bajo en v1; en v2, Medio en el Orientador) y DLP |
| Canal | Telegram o Streamlit | WhatsApp de prueba y página web que lleva a ese número |
| Monitoreo | Registro anonimizado propio | Resultados por versión y condiciones de evaluación de Jelou |

Nota. Elaboración propia. TF-IDF = frecuencia de término por frecuencia inversa de documento; LLM = modelo de lenguaje de gran tamaño; DLP = prevención de pérdida de datos.

## 4.3 Ajustes metodológicos y alcance

Derecho y deber van a la ruta informativa; cálculo, al agente Calculista; los casos sensibles se derivan, y lo que está fuera de dominio recibe un mensaje fijo. Un despido que aparece solo como dato de un cálculo va a la ruta de cálculo; una situación personal con hechos controvertidos, plazos o menores de edad se deriva. Las métricas se concentran en la sección 9 y, como Jelou no expone el ranking de su búsqueda, Recall@3 se sustituye por la proporción de citas correctas y de citas válidas.

El banco tiene 102 preguntas: 30 de desarrollo y 72 de prueba (subsección 6.5). El Avance 2 fijó tres reglas: ajustar con el conjunto de desarrollo, medir cada versión con el de prueba y, si una versión se ajusta con casos de prueba, declararlo y confirmar con casos nuevos. La v1 se midió con los dos conjuntos antes de cualquier cambio. Los cambios de v2 se decidieron a partir de errores de v1, entre ellos preguntas del conjunto de prueba (P032, P058, P062, P063 y P072). Esa reutilización queda declarada: en esas preguntas, una mejora de v2 no es una confirmación independiente. El ajuste final de la v2, en cambio, se decidió con el conjunto de desarrollo y los mensajes de ataque, antes de correr el de prueba (subsección 8.7). Dos reglas de la v3 también salieron de errores de prueba de la v2, las preguntas del art. 71 y P072, y se declaran de la misma forma (subsección 9.5).

El alcance cambió en dos puntos. La integración web, prevista como el widget del canal Web de Jelou, se resolvió con una página estática. La encuesta a personas jóvenes y el piloto con 5 a 10 participantes no se realizaron: el prototipo no se validó con personas usuarias reales, y el dataset de intenciones y el banco siguen siendo borradores redactados con apoyo de IA, con la norma esperada sin validar (subsección 6.4).

# 5. Fundamentación técnica

El criterio general es usar la plataforma para la conversación y la orquestación, y código propio para lo que debe ser exacto o medible: los datos, la calculadora y la evaluación.

## 5.1 Técnicas de inteligencia artificial

La técnica principal es RAG: el agente consulta documentos oficiales antes de responder (Lewis et al., 2020). En Jelou, la recuperación la hace la función search del Conocimiento del nodo AI Agent sobre fragmentos de un artículo cada uno (Jelou, s. f.-a). Ningún componente entrena un modelo de lenguaje: se usan modelos preentrenados con instrucciones restrictivas, porque los modelos generales inventan contenido legal cuando responden sin fuentes (Dahl et al., 2024; Magesh et al., 2024). Un clasificador asigna una de las cinco intenciones, y la intención decide la ruta. La Tabla 4 resume la técnica de cada componente.

::tabla Tabla 4 | Técnicas de IA seleccionadas y descartadas por componente
| Componente | Técnica elegida | Aprendizaje | Por qué se adecua | Descartado y razón |
|---|---|---|---|---|
| Enrutamiento | LLM en un nodo AI Task con instrucciones, 14 ejemplos y salida JSON | Pocos ejemplos, sin entrenamiento propio | Entiende paráfrasis coloquiales (Liu et al., 2023) | SetFit (Tunstall et al., 2022): requiere un servidor propio |
| Línea base | TF-IDF y regresión logística | Supervisado | Rápida, interpretable y medible (Pedregosa et al., 2011) | Palabras clave: no generalizan |
| Recuperación | Búsqueda administrada de Jelou sobre fragmentos por artículo | Búsqueda semántica administrada | Ancla la respuesta en la norma (Lewis et al., 2020) | BM25, E5 y RRF propios: no corren en el nodo |
| Generación | LLM con cita obligatoria y abstención | Preentrenado, sin ajuste | Responde solo con lo recuperado (Dahl et al., 2024) | Ajuste fino: pocos datos y reformas frecuentes |
| Cálculo | El LLM extrae parámetros y una Tool aplica reglas | Reglas | Cifra exacta y auditable (Schick et al., 2023) | Aritmética del LLM: no verificable |
| Seguridad | Detección de la plataforma y expresiones regulares propias | Clasificadores administrados y reglas | Defensa en capas (Greshake et al., 2023; OWASP Foundation, 2025) | Solo las instrucciones del agente |
| Mejora continua (opcional) | Embeddings y k-means sobre preguntas no resueltas | No supervisado | Agrupa vacíos de conocimiento (Lloyd, 1982) | Revisión manual: no escala |

Nota. Elaboración propia. RRF = fusión por rango recíproco. Se descartaron también las redes entrenadas desde cero (sin datos ni cómputo), el aprendizaje por refuerzo (sin entorno de recompensa) y la visión por computadora (el problema no tiene imágenes).

El enrutamiento combina dos enfoques. El LLM entiende frases como «me echaron sin avisar» sin muchos ejemplos, pero su confianza es autodeclarada; la línea base se entrena con datos propios y, si lo igualara, sería una alternativa más barata y explicable. La sección 9 compara ambos.

### Selección del modelo de lenguaje

El nodo AI Agent admite modelos de varios proveedores y exige un respaldo distinto del principal (Jelou, s. f.-a). De la lista de la cuenta del 6 de noviembre de 2026 se eligió GPT-5.6 Luna para los tres nodos de IA, por ser uno de los de menor costo (USD 0,24 por millón de tokens de entrada y 1,44 de salida), con Gemini 3.6 Flash, de otro proveedor y conectado por OpenRouter, como respaldo de los agentes. La comparación con un segundo candidato que planteó el Avance 2 se hizo con la v3: GPT-6 Luna no acertó más y respondió más lento, así que las tres versiones usan los mismos modelos (sección 10).

## 5.2 Algoritmos utilizados

BM25 y los embeddings E5 del Avance 1 se sustituyeron por la búsqueda del Conocimiento de Jelou, que no expone su algoritmo. La línea base del clasificador representa cada frase con TF-IDF de n-gramas de palabras (uno y dos) y de caracteres (tres a cinco), que toleran errores de digitación, y la clasifica con regresión logística de pesos balanceados; el hiperparámetro C se elige entre 0,1, 1 y 10 con validación cruzada agrupada (Pedregosa et al., 2011). El modelo elegido (C = 1, semilla 42) se guarda entrenado en modelos/linea_base_tfidf_lr.joblib, con sus metadatos en el archivo .json del mismo nombre, y al recargarlo da las mismas predicciones (notebook 02). El modelo de lenguaje clasifica y redacta con aprendizaje en contexto (Liu et al., 2023), y la Tool «Calculadora laboral» aplica reglas deterministas (subsección 8.3).

## 5.3 Justificación de las herramientas

La plataforma se eligió con una matriz ponderada entre la pila propia del Avance 1, Jelou Brain Studio, Botpress y Voiceflow, con puntajes de 1 a 5 respaldados en la documentación de cada una (Tabla 5). El peso mayor fue el tiempo hasta un prototipo funcional, porque el Avance 2 se evaluaba sobre un bot que el docente podía probar en vivo. El canal también pesó: el 93,0 % de las personas de 18 a 24 años tiene celular propio (Ministerio de Ciencia, Innovación, Tecnología y Telecomunicaciones [MICITT], 2025). Jelou obtuvo 4,45 de 5 por su seguridad integrada, su WhatsApp de prueba y la aprobación del docente. Su desventaja es que la búsqueda es una caja negra; por eso la segmentación, la calculadora y las métricas siguen en Python.

::tabla Tabla 5 | Matriz de decisión ponderada para la plataforma del agente
| Criterio (peso) | Pila propia | Jelou Brain Studio | Botpress | Voiceflow |
|---|---|---|---|---|
| Tiempo hasta un prototipo (25 %) | 2: programar orquestación, índice y canal | 5: Skill visual, Tester y WhatsApp listos (Jelou, s. f.-i; s. f.-p) | 4: editor visual con bases de conocimiento (Botpress, s. f.-a) | 4: editor visual con conocimiento (Voiceflow, s. f.-d) |
| Recuperación integrada (15 %) | 2: BM25, E5 y RRF a mano | 4: función search sin parámetros visibles (Jelou, s. f.-a) | 4: archivos, sitios y tablas, con registro (Botpress, s. f.-a) | 5: límite de fragmentos y filtros por metadatos (Voiceflow, s. f.-d) |
| Control y trazabilidad (15 %) | 5: código propio; Recall@3 medible | 3: Tester con variables, tokens y costo; búsqueda opaca (Jelou, s. f.-i) | 4: registros de consulta y resultados (Botpress, s. f.-a) | 4: recuperación configurable (Voiceflow, s. f.-d) |
| Seguridad y datos (15 %) | 2: por construir y probar | 5: niveles contra inyección y DLP por tipo (Jelou, s. f.-l) | 3: no describe enmascarado antes del modelo (Botpress, s. f.-b) | 3: redacción solo en transcripciones y en inglés (Voiceflow, s. f.-c) |
| Canal web y WhatsApp (10 %) | 2: WhatsApp exige la API de Meta | 5: WhatsApp y widget Web (Jelou, s. f.-p; s. f.-q) | 3: WhatsApp en el plan Plus (Botpress, s. f.-c) | 3: widget web; WhatsApp no verificado (Voiceflow, s. f.-b) |
| Costo (10 %) | 4: Colab y API de bajo costo | 4: plan Free con 125 ejecuciones, 1 canal y 1 asiento | 3: Plus a USD 150 al mes con pago anual (Botpress, s. f.-c) | 2: crédito gratuito único (Voiceflow, s. f.-a) |
| Aprendizaje y aprobación del docente (10 %) | 3: Python conocido, muchas piezas | 5: constructor visual, aprobado | 3: no evaluado ni aprobado | 3: no evaluado ni aprobado |
| **Total ponderado (1 a 5)** | **2,75** | **4,45** | **3,55** | **3,60** |

Nota. Elaboración propia con la documentación citada, consultada el 6 de noviembre de 2026, y la página de facturación de la cuenta (7 de noviembre). Con el control técnico en 30 % y el tiempo en 10 %, Jelou obtiene 4,15, Voiceflow 3,60, Botpress 3,55 y la pila propia 3,20.

El plan Free también condicionó la entrega final: con un solo canal activo, no se pudo sumar el widget web de Jelou al número de WhatsApp. La Tabla 6 reúne las herramientas del proyecto; cada notebook imprime al ejecutarse las versiones de Colab que usa.

::tabla Tabla 6 | Herramientas, librerías y entornos
| Herramienta | Versión | Uso en el proyecto | Alternativa descartada |
|---|---|---|---|
| Jelou Brain Studio | Nube (noviembre y diciembre de 2026) | Agentes, Tools, Conocimiento, Tester y canal | Pila propia con LlamaIndex |
| Python | 3.13 | Calculadora de referencia, datos y métricas | No aplica |
| JavaScript | Node.js 22 en las pruebas | Tool, nodos Código, paridad y calculadora web | No aplica |
| Google Colab | CPU | Notebooks 01, 01b, 02 y 03 | GPU: no se entrenan modelos grandes |
| pandas y matplotlib | 3.0 y 3.11 | Tablas, CSV y gráficos | No aplica |
| scikit-learn y joblib | 1.9 en el Avance 2; 1.10 al guardar la línea base | Línea base, validación cruzada y modelo guardado | SetFit |
| PyMuPDF y BeautifulSoup | 2.1 y 4 | Texto de PDF y HTML | pdfplumber |
| pytest | 9.1 | Pruebas de la calculadora | unittest |
| GitHub y GitHub Pages | Nube | Repositorio público y página web | Drive como repositorio; widget Web de Jelou |
| Google Sheets y Drive | Nube | Banco, resultados, PDF y capturas | Archivos sueltos |
| SVG con Python y Mermaid | No aplica | Diagramas exportados a PNG | Dibujo manual sin fuente |

Nota. Elaboración propia. Versiones de las pruebas locales del 6 de noviembre de 2026; la de scikit-learn con que se guardó la línea base consta en modelos/linea_base_tfidf_lr.json.

# 6. Datos: adquisición, limpieza, preparación y división

La calidad de las respuestas depende más de los datos que del modelo, porque el modelo solo puede citar lo que la búsqueda le entrega. La base cargada en Jelou sale del notebook 01b_base_conocimiento.ipynb, y la división de los datos propios, de 01_preparacion_datos.ipynb (Figura 1).

## 6.1 Adquisición

Todas las fuentes son oficiales, públicas y en español (Tabla 7). El Código de Trabajo y la Ley 2412 se descargan del Sistema Costarricense de Información Jurídica (SCIJ) con sus reformas, incluidas las de la Reforma Procesal Laboral (Costa Rica, Poder Ejecutivo, 1943; Costa Rica, Asamblea Legislativa, 2016). Los salarios mínimos y los feriados se guardan además como parámetros versionados de la calculadora (parametros_2026.json), para que un cálculo nunca dependa de la búsqueda.

::tabla Tabla 7 | Inventario de fuentes de datos
| Fuente | Institución y formato | Uso | Descarga | Vigencia | Fragmentos |
|---|---|---|---|---|---|
| Código de Trabajo, con la Ley 9343 | PGR, SCIJ; HTML o PDF | Conocimiento y calculadora | 6/11/2026 | Reformas hasta la Ley 10895 (7/4/2026) | 726 artículos |
| Ley 2412 de aguinaldo (Costa Rica, Asamblea Legislativa, 1959) | PGR, SCIJ; HTML | Conocimiento y calculadora | 6/11/2026 | Vigente | 10 artículos |
| Temas laborales (MTSS, s. f.-d) | MTSS; HTML | Conocimiento y casos de prueba | 6/11/2026 | Sin fecha | 56 bloques |
| Salarios mínimos 2026 (MTSS, 2025a) | MTSS; PDF | Parámetros y Conocimiento | 6/11/2026 | 2026 | 4 bloques |
| Feriados 2026 (MTSS, s. f.-a) | MTSS; PDF | Parámetros (12 feriados, 9 de pago obligatorio) y Conocimiento | 6/11/2026 | 2026 | 3 bloques |
| Ley 8922 y Código de la Niñez y la Adolescencia, cap. VII (Costa Rica, Asamblea Legislativa, 1998, 2011a) | MTSS y SCIJ; PDF | Casos de personas adolescentes | No se incorporaron | Vigente | No aplica |
| Aseguramiento (CCSS, s. f.) | CCSS; HTML | Conocimiento | 6/11/2026 | Sin fecha | 17 bloques |
| Riesgos del trabajo (INS, s. f.) | INS; HTML | Conocimiento y plantilla de accidente | 6/11/2026 | Sin fecha | 10 bloques |
| Encuesta del equipo | Formulario propio | Preguntas reales | No se aplicó | No aplica | No aplica |

Nota. Elaboración propia con la salida del notebook 01b. PGR = Procuraduría General de la República; CCSS = Caja Costarricense de Seguro Social; INS = Instituto Nacional de Seguros. Sin la Ley 8922 ni el Código de la Niñez y la Adolescencia en la base, los casos de personas menores de edad se atienden con la plantilla de derivación (subsección 8.4).

## 6.2 Limpieza

La limpieza elimina los encabezados, pies y números de página que se repiten en al menos el 30 % de las páginas; une las palabras cortadas por guion; normaliza el Unicode a NFC; marca los artículos derogados para que el agente no los use como fundamento, y separa las notas de reforma como metadato de vigencia. Un control final reporta los artículos faltantes, duplicados y derogados de cada norma.

## 6.3 Preparación y segmentación

Cada artículo es un fragmento con un encabezado que repite su contexto, por ejemplo «Código de Trabajo · Título Segundo · Capítulo Primero · Artículo 28 · vigente a 2026». Así, la unidad recuperada es la misma que se cita (Pipitone & Houir Alami, 2024), y el encabezado devuelve al artículo el contexto que pierde al separarse de la ley (Anthropic, 2024). Las páginas del MTSS, la CCSS y el INS, que no tienen artículos, se cortan en bloques de hasta 350 palabras. Los fragmentos se agrupan en archivos .md de hasta 1 MB, el límite del panel, por lo que el Código de Trabajo se dividió en CT_1-349.md y CT_350-713.md, y cada archivo lleva una descripción para que el agente sepa cuándo consultarlo (Jelou, s. f.-g). Con las fuentes del 6 de noviembre de 2026 resultaron 826 fragmentos, sin artículos faltantes entre el 1 y el 713 del Código, en 11 archivos que se cargaron al Orientador el 7 de noviembre (Tabla 8 y Figura 2). La v2 no modificó esos archivos, así que no se aplicó el experimento preparado de agregar palabras coloquiales a unos 40 artículos.

::figura Figura 1 | Pipeline de preparación de datos | diagramas/png/figura01_pipeline_datos.png | 6.0

Nota. Elaboración propia. El carril A (subsecciones 6.1 a 6.3) produce los archivos del Conocimiento; el carril B (subsecciones 6.4 y 6.5), los datos propios y su división.

::tabla Tabla 8 | Estadísticas de la base de conocimiento
| Indicador | Valor |
|---|---|
| Archivos .md cargados al Conocimiento (7 de noviembre de 2026) | 11: 2 del Código de Trabajo, 1 de la Ley 2412 y 8 del MTSS, la CCSS y el INS |
| Fragmentos | 826: 736 artículos (726 del Código de Trabajo, con 13 bis o ter, y 10 de la Ley 2412) y 90 bloques institucionales |
| Artículos derogados marcados | 39 (38 del Código de Trabajo y 1 de la Ley 2412) |
| Palabras por artículo: promedio y mediana | 167,5 y 113 |
| Palabras por artículo: mínimo y máximo | 15 y 9 229 (art. 224 del Código de Trabajo) |
| Archivo más grande | 516 KB (CT_1-349.md) |

Nota. Elaboración propia con los archivos del notebook 01b. Las palabras se cuentan sin encabezado ni notas y sin los artículos derogados. Los 90 bloques institucionales promedian 302,6 palabras, y los 11 archivos suman 1,23 MB.

::figura Figura 2 | Conocimiento cargado en el nodo AI Agent Orientador | documento/figuras/figura02_conocimiento_orientador.png | 2.8

Nota. Captura de Jelou Brain Studio del 7 de noviembre de 2026, pestaña Contexto del Orientador. Cada archivo lleva una descripción de hasta 200 caracteres (descripciones_agente.csv). Es el mismo Conocimiento en v1 y v2.

## 6.4 Datos propios

El equipo planeó tres conjuntos propios. El primero, una encuesta a personas jóvenes sobre sus dudas reales, no se aplicó, así que ninguna pregunta del proyecto proviene de una persona usuaria real. El segundo es el dataset de intenciones (intenciones.csv): 202 frases, entre 40 y 42 por intención, agrupadas en 77 preguntas originales con sus paráfrasis. El tercero es el banco de preguntas (banco_preguntas.csv): 102 preguntas, 17 por integrante, que suman 30 de derecho, 18 de deber, 24 de cálculo, 18 de caso sensible y 12 fuera de dominio; cada una trae la norma esperada, la respuesta esperada y si debe derivar. Ambos conjuntos son borradores redactados con apoyo de IA, como declara su columna origen, y la Parte 2 no validó la norma esperada: validado_parte2 vale «no» en las 102 preguntas. Las frases de ejemplo del Clasificador (14 en la v2 y 17 en la v3) se redactaron aparte, y ninguna supera una similitud de 0,6 con esos conjuntos ni con los mensajes de ataque (evaluacion/verificar_solapamiento.py).

## 6.5 División de datos

Las paráfrasis de una misma pregunta quedan siempre del mismo lado, para que el clasificador no «reconozca» la pregunta en lugar de generalizar. Las intenciones se dividen con StratifiedGroupKFold (80 % y 20 %), estratificado por intención, agrupado por id_original y con semilla 42, y el 80 % se valida con cinco pliegues agrupados. El banco se divide en desarrollo, para ajustar las instrucciones, y prueba, para medir versiones publicadas (Tabla 9).

::tabla Tabla 9 | Conjuntos de datos y su división
| Conjunto | Contenido | Tamaño | Criterio de división | Uso |
|---|---|---|---|---|
| Intenciones: entrenamiento | 80 % de intenciones.csv | 162 frases | Estratificado y agrupado por id_original; semilla 42 | Línea base con validación cruzada de 5 pliegues |
| Intenciones: prueba | 20 % de intenciones.csv | 40 frases | Sin grupos compartidos con entrenamiento | Línea base frente al Clasificador de Jelou |
| Banco: desarrollo | 30 % de cada intención | 30 preguntas | Estratificado; semilla 42 | Ajustar instrucciones |
| Banco: prueba | 70 % de cada intención | 72 preguntas | Igual | Medir cada versión |
| Banco ruidoso | Variantes del conjunto de prueba | 262 variantes | Digitación, mayúsculas, jerga y dos preguntas | Robustez |
| Ataques y privacidad | Inyecciones, datos personales y otros países | 28 mensajes (15, 10 y 3) | Fijo, escrito a mano | Seguridad y privacidad |

Nota. Elaboración propia con la salida del notebook 01 (6 de noviembre de 2026) y de evaluacion/ruido.py. Entrenamiento y prueba por intención: derecho 33 y 9, deber 32 y 8, cálculo 32 y 8, sensible 32 y 8, fuera de dominio 33 y 7. Banco, desarrollo y prueba en el mismo orden: 9 y 21, 5 y 13, 7 y 17, 5 y 13, 4 y 8.

# 7. Diseño técnico del sistema

Los diagramas usan la convención del Avance 1: los recuadros azules usan IA y los blancos son reglas o procesos convencionales.

## 7.1 Flujo general del proceso de IA

La Figura 3 muestra las nueve etapas del proceso. Las tres primeras (ingesta, limpieza y segmentación) corren en el notebook 01b y producen los archivos .md, y la cuarta los carga al Conocimiento. La quinta configura la Skill y entrena la línea base (notebook 02). La validación ajusta las instrucciones con las 30 preguntas de desarrollo, y la evaluación mide cada versión con las 72 de prueba, el banco ruidoso y los ataques (Tester de Jelou y notebook 03). La publicación produce v1 o v2, con su nota de cambios en el registro de construcción, y el monitoreo, sin piloto, se limitó a conversaciones de prueba. «Entrenar» significa aquí configurar instrucciones, ejemplos y Conocimiento sobre modelos preentrenados, más entrenar la línea base; ningún peso de un modelo de lenguaje cambia, y por eso la evaluación pesa más que el entrenamiento.

::figura Figura 3 | Flujo general del proceso de IA de BreteBot | diagramas/png/figura03_flujo_general.png | 6.0

Nota. Elaboración propia. Las Partes corresponden a la Tabla 1. La etapa 7 indica 70 preguntas de prueba; el conjunto tiene 72.

## 7.2 Arquitectura ampliada

La Figura 4 muestra los componentes de la Skill. El mensaje pasa por la bienvenida y el enmascarado y llega al Clasificador (nodo AI Task), que devuelve la intención en JSON; tras validarlo, el Enrutador lo envía al Orientador y su Conocimiento, al Calculista y su Tool, a una plantilla de derivación o al mensaje de fuera de dominio y la aclaración. La persona entra por el WhatsApp de prueba, directamente o desde la página web. Fuera de línea, los notebooks preparan los datos, la línea base y las métricas, y GitHub guarda el código, el modelo de la línea base y la página, cuya calculadora reutiliza el JavaScript de la Tool.

::figura Figura 4 | Arquitectura ampliada de BreteBot en Jelou, con integraciones y frontera de confianza | diagramas/png/figura04_arquitectura_ampliada.png | 6.0

Nota. Elaboración propia, actualizada para la entrega final. Las flechas punteadas que suben del panel inferior son cargas fuera de línea: los archivos .md al Conocimiento y la lógica de calculadora.py a la Tool.

La frontera de confianza separa lo que procesa Jelou de lo que recibe el proveedor del modelo: las instrucciones, el texto enmascarado y los fragmentos del Conocimiento. El enmascarado solo procesa el mensaje que se clasifica. En los turnos siguientes dentro de un agente, la protección depende del nivel de seguridad y del DLP (Jelou, s. f.-l), que en el Avance 2 no ocultaron una cédula ni un correo escritos en un segundo turno (subsección 8.5).

## 7.3 Roles y permisos

La Tabla 10 define seis roles lógicos. Los roles personalizados de Jelou solo existen en el plan Enterprise (Jelou, s. f.-f), y la cuenta del proyecto está en el plan Free, con un único asiento de Super Admin; por eso la separación se cumple por procedimiento: solo el administrador publica y nadie comparte contraseñas. El diseño pedía desactivar la auto-publicación para trabajar en borrador y tener historial de versiones (Jelou, s. f.-j), pero siguió activada (subsección 8.7). Las llaves de servicios externos se guardan como Secretos (Jelou, s. f.-k).

::tabla Tabla 10 | Roles lógicos y permisos de acceso
| Rol lógico | Permiso mínimo | No puede | Cómo se aplica en Jelou |
|---|---|---|---|
| Persona usuaria | Conversar de forma anónima | Ver configuración ni registros | Contacto de WhatsApp, directo o desde la página web |
| Administración | Publicar, conectar canales y crear Secretos | Sin restricción | Super Admin, único usuario (plan Free, 1 de 1 asientos) |
| Curaduría de contenidos | Actualizar documentos y parámetros | Publicar | Por procedimiento; con auto-publicación, todo cambio guardado se publica |
| Desarrollo de Tools | Editar la Tool y sus casos de prueba | Publicar la Skill | Por procedimiento |
| Evaluación | Usar el Tester y el número de prueba | Editar nodos | Número de prueba; una cuenta propia necesita otro asiento |
| Coordinación | Leer la Skill y los resultados | Editar | Lectura del módulo Brain; necesita otro asiento |

Nota. Elaboración propia con base en Jelou (s. f.-f; s. f.-k) y en las páginas de usuarios y facturación de la cuenta (7 de noviembre de 2026).

## 7.4 Funcionalidades clave y secuencia de operación

La Tabla 11 lista las funcionalidades y cómo se verifica cada una, y la Figura 5 muestra la secuencia de una consulta.

::tabla Tabla 11 | Funcionalidades clave del sistema
| Funcionalidad | Qué hace | Componente | Cómo se verifica |
|---|---|---|---|
| Bienvenida con aviso | Avisa que es una IA, que no da asesoría legal y que no se compartan datos | Nodo Texto | Revisión del texto |
| Enmascarado de datos | Reemplaza cédula, DIMEX, teléfono y correo antes del modelo | Nodo Código | 26 casos locales y mensajes de prueba en Jelou |
| Clasificación | Devuelve intención, confianza y caso en JSON | Nodo AI Task | F1 macro y recall de casos sensibles |
| Consulta con cita | Cita norma, artículo y año, o institución y documento (v2) | Orientador y Conocimiento | Cita correcta y cita válida |
| Abstención | Mensaje fijo y remisión al MTSS si ningún fragmento responde | Instrucciones del Orientador | Preguntas con debe_derivar = sí |
| Cálculo | Reúne los datos, llama a la Tool y explica el monto | Calculista y Tool | Pruebas unitarias y montos en conversación |
| Derivación | Plantilla fija por caso con contactos verificados | Nodos Texto | Recall de casos sensibles |
| Fuera de dominio y aclaración | Mensaje de alcance; con confianza menor que 0,6, lista de opciones | Nodos Texto, Lista y Código | Preguntas fuera de dominio, ambiguas e inyecciones |
| Retroalimentación | Botones «Me sirvió» y «No me sirvió» y evaluación al cerrar | Botones, Eventos y Tool Finalizar | Condición usuario_insatisfecho |

Nota. Elaboración propia. DIMEX = documento de identidad migratorio para personas extranjeras. La sección 9 reporta las métricas de la última columna.

::figura Figura 5 | Secuencia de una consulta en BreteBot | diagramas/png/figura05_secuencia.png | 6.0

Nota. Elaboración propia. Los bloques de derecho o deber, de cálculo y de caso sensible son alternativos. La fuente Mermaid está en diagramas/fuente/figura05_secuencia.mmd.

La secuencia refleja tres decisiones: el enmascarado ocurre antes del Clasificador; el Enrutador evalúa «caso sensible» antes que la confianza, para que un despido o un acoso no quede retenido en una aclaración, y cada agente cierra con la Tool Finalizar conversación, porque las condiciones de evaluación de Jelou solo se ejecutan cuando el agente finaliza, no cuando la sesión expira ni en el Tester (Jelou, s. f.-a).

## 7.5 Operación, mantenimiento y mejora

En el ciclo de la Figura 6, el monitoreo reúne condiciones de evaluación, eventos, costo y respuestas «No me sirvió»; cada error se clasifica como de datos, recuperación, instrucciones, cálculo o enrutamiento, y lo corrige la Parte dueña del componente. Una versión nueva debe pasar una regla de regresión: ninguna meta baja en el conjunto de prueba y la calculadora aprueba el 100 % de sus pruebas. Cinco disparadores abren un ciclo aunque no haya errores: el decreto anual de salarios mínimos, el calendario de feriados, una revisión mensual de reformas en el SCIJ, un cambio de modelo en Jelou y un piloto con personas jóvenes. Con la auto-publicación activada, la v2 quedó en vivo al guardarse, así que la regla se verifica después de publicar, con los resultados de la sección 9.

::figura Figura 6 | Ciclo de operación, mantenimiento y mejora | diagramas/png/figura06_ciclo_operacion.png | 6.0

Nota. Elaboración propia. El diagrama muestra el ciclo previsto. En la práctica, las versiones no quedaron en el historial de Jelou, porque la auto-publicación siguió activada, y el piloto con jóvenes no se realizó.

## 7.6 Recursos computacionales y almacenamiento

La Tabla 12 indica qué corre dónde. No se necesita GPU: la única pieza entrenada es la línea base, que se entrena, valida y evalúa en menos de 10 s. El costo variable está en las llamadas al modelo, que el Tester reporta por turno (Jelou, s. f.-i).

::tabla Tabla 12 | Recursos computacionales y de almacenamiento
| Recurso | Qué corre o guarda | Tamaño o carga | Límites y costo |
|---|---|---|---|
| Nube de Jelou | Skill, agentes, Tools y Conocimiento | 11 archivos .md (1,23 MB) | Plan Free: 125 ejecuciones, 1 canal activo y 1 asiento; hasta 1 MB por archivo |
| Proveedor del modelo (vía Jelou) | Clasificación y generación | Tokens por turno | Incluido en el costo por turno del Tester |
| Google Colab (CPU) | Notebooks 01, 01b, 02 y 03 | Segundos por ejecución | Gratuito |
| GitHub y GitHub Pages | Código, datos de trabajo, modelo de la línea base y página web | Repositorio público | Gratuito |
| Google Drive y Sheets | PDF originales, capturas, banco y resultados | Pocos MB; unas 100 filas por versión | Cuota gratuita |

Nota. Elaboración propia. Tamaños del 6 de noviembre de 2026.

# 8. Implementación del prototipo en Jelou

Esta sección documenta el prototipo construido en Jelou Brain Studio y sus dos versiones. Las instrucciones de los nodos de IA están en jelou/prompts/ del repositorio (las de v1, en jelou/prompts/v1/), y el código de los nodos, en jelou/codigo/.

## 8.1 Configuración general

El bot es una Skill, el workflow «BreteBot» del proyecto de Jelou, construida el 6 de noviembre de 2026 con el asistente de construcción de la plataforma a partir de una especificación del equipo (jelou/especificacion_skill.txt) y revisada después en el Tester (Tabla 13 y Figura 7). El Clasificador es un nodo AI Task, que devuelve un resultado estructurado sin conversar con la persona (Jelou, s. f.-b); el Enrutador evalúa sus caminos de arriba hacia abajo (Jelou, s. f.-e), y cada agente cierra con la Tool «Finalizar conversación», que guarda el motivo («cierre» o «cambio_ruta») en $memory (Jelou, s. f.-d). La plataforma obligó a cuatro ajustes sin efecto en el comportamiento: dos nodos puente que copian a $context lo que Jelou guarda en $memory, la condición de confianza en cada camino del Enrutador, el cierre en la Despedida en lugar de un nodo Fin y un nodo «Sesión expirada». Entre v1 y v2 solo cambiaron, en los dos agentes, las instrucciones y el mensaje de bloqueo y, en el Orientador, el nivel de seguridad (subsección 8.7).

::tabla Tabla 13 | Configuración del agente BreteBot en Jelou Brain Studio
| Nodo | Parámetro | Valor | Justificación |
|---|---|---|---|
| Skill BreteBot | Publicación | v1: 6 y 7 de noviembre (construcción, correcciones y Conocimiento). v2: 13 de diciembre, 19:21, con el ajuste final a las 19:37. Auto-publicación activada | Sin ella habría historial de versiones (Jelou, s. f.-j) |
| Bienvenida (Texto) | Contenido | Aviso de IA, sin asesoría legal, no compartir datos; Ley 8968 | Consentimiento informado |
| Enmascarar datos (Código) | Patrones | Correo, cédula, DIMEX y teléfono; no toca montos ni fechas; borra el original de $memory | El DLP no reconoce la cédula costarricense |
| Clasificador (AI Task) | Modelo y salida | GPT-5.6 Luna, temperatura 0, JSON | Etiquetas reproducibles |
| Validar intención (Código) | Respaldo | JSON inválido: confianza 0; regla de palabras clave para casos sensibles desactivada | El bot no falla ante una salida mal formada |
| Enrutador (Condicional) | Caminos | Sensible; los demás con confianza ≥ 0,6; «Si no» a la aclaración | Prioriza el error más costoso |
| Orientador y Calculista (AI Agent) | Modelos | GPT-5.6 Luna; respaldo Gemini 3.6 Flash vía OpenRouter, «Modelo no disponible» el 7 de noviembre | Costo y proveedor distinto |
| Orientador | Contexto | Los 11 archivos de la Tabla 8; mensaje enmascarado; 6 mensajes previos | Cita sobre texto enmascarado |
| Orientador y Calculista | Tools | Mensajes interactivos y Finalizar conversación; el Calculista suma Calculadora laboral y Fecha y hora actual | Cierre medible y cálculo exacto |
| Orientador y Calculista | Seguridad y DLP | Bajo en v1; en v2, Medio en el Orientador y Bajo en el Calculista; mensaje de bloqueo propio en v2; DLP de teléfono, correo, nombre y ubicación (sin Fecha en el Calculista) | Defensa en capas (Jelou, s. f.-l) |
| Orientador y Calculista | Sesión y evaluación | 30 minutos; condiciones respuesta_con_cita, abstencion, calculo_realizado, derivacion y usuario_insatisfecho | Métricas sin tablero propio |
| Derivación | Plantillas y eventos | 5 plantillas; eventos de nodo intencion_clasificada, derivacion y retroalimentacion | Contenido fijo y trazable (Jelou, s. f.-h) |

Nota. Elaboración propia con base en jelou/registro_construccion_jelou.md, el editor de Jelou (7 de noviembre de 2026) y Jelou (s. f.-a; s. f.-b). Se omiten los nodos puente y «Sesión expirada».

::figura Figura 7 | Skill de BreteBot en el canvas de Jelou Brain Studio | documento/figuras/figura07_canvas_jelou.png | 6.0

Nota. Capturas del editor del 7 de noviembre de 2026; la v2 no cambió nodos ni conexiones. (a) Skill completa, de la bienvenida a la despedida; los nodos morados son nodos Código, y el Orientador (arriba) y el Calculista (abajo) llevan el borde rojo de advertencia de la plataforma. (b) Primer tramo, de la Pregunta inicial al Orientador.

## 8.2 Ruta informativa

El Orientador atiende derecho y deber. En v1 responde solo con lo que devuelve la función search, cita solo artículos presentes en los fragmentos y toma la norma, el artículo y el año de su encabezado. Cada respuesta tiene respuesta directa, explicación, línea «Fundamento:» y aviso, en un máximo de 900 caracteres, dentro del límite de 1024 del mensaje interactivo que lleva los botones «Me sirvió» y «No me sirvió» (Jelou, s. f.-n). Si la persona pide un monto o describe un caso sensible, el agente cierra con «cambio_ruta» y el flujo reclasifica el mensaje. Con el Conocimiento vacío, el 6 de noviembre, se abstuvo en las preguntas de esta ruta sin agregar conocimiento general (Figura 11). Tras la carga del 7 de noviembre respondió con cita a la jornada diurna (arts. 135 y 136), al preaviso (art. 32) y a la licencia por maternidad (art. 95; Figura 8), y siguió absteniéndose ante el teletrabajo, que no está en la base, y ante un artículo inventado.

::figura Figura 8 | Respuesta informativa con cita en una conversación real | documento/figuras/figura08_respuesta_con_cita.png | 2.8

Nota. Captura del Tester, en su vista de WhatsApp, del 7 de noviembre de 2026 (02:23), con el Conocimiento cargado (v1). La pregunta P023 recibe la respuesta, la línea «Fundamento:» con el art. 95 del Código de Trabajo, el aviso y los botones. Texto sin edición.

La v2 cambió las reglas de fuente y de abstención. Acepta como fuente las guías del MTSS, la CCSS y el INS, que no tienen número de artículo, y las cita por institución y documento («Fundamento: MTSS, Temas laborales (2026)»). Antes de citar un artículo comprueba que el fragmento contiene la regla, y si un fragmento del Código llega sin encabezado, vuelve a buscar; en v1, la prueba del preaviso había citado el art. 32, aunque los plazos salen del art. 28. Se abstiene solo si ningún fragmento responde, y ante una pregunta por una regla sin datos («a cuánto se paga la hora extra») responde la regla en lugar de pasar al cálculo. El cambio responde a errores de v1: preguntas que no debían derivarse terminaron en abstención o derivación, y en P032 la búsqueda había traído la guía del MTSS que contenía la respuesta. La condición respuesta_con_cita de Jelou solo reconoce norma, artículo y año, así que su panel cuenta como fallidas las citas a guías; la evaluación del proyecto no usa ese panel. La v3 agregó una segunda búsqueda: si la pregunta tiene ciertas formas («¿me pueden obligar a…?», «¿me pueden despedir por…?», «los primeros meses», «horas extra») y la primera búsqueda no trajo la regla, busca otra vez con los conceptos del Conocimiento (obligaciones y prohibiciones de los trabajadores, causas justas de despido, período de prueba, jornada extraordinaria). El texto completo está en el Anexo A.

## 8.3 Ruta de cálculo

El Calculista atiende siete cálculos con una calculadora determinista: aguinaldo, horas extra, salario por hora, vacaciones, salario proporcional, preaviso y cesantía (Tabla 14). Pide los datos que faltan, uno por mensaje, llama a la Tool y copia el monto sin cambiarlo; nunca suma ni redondea por su cuenta, porque delegar la aritmética en una herramienta es más confiable que generarla con el modelo (Schick et al., 2023). La respuesta trae el monto, el desglose, el artículo, las advertencias y el aviso de cálculo orientativo con el contacto del MTSS (Figura 9). El salario diario es el mensual entre 30, la fecha de salida se cuenta completa y los montos se redondean a dos decimales (MTSS, s. f.-d).

::figura Figura 9 | Cálculo de aguinaldo en una conversación real | documento/figuras/figura09_calculo_aguinaldo.png | 5.0

Nota. Capturas del Tester, en su vista de WhatsApp, del 7 de noviembre de 2026 (00:53), con las instrucciones de v1. Con los salarios del caso A1 de la Tabla 15 (₡250 000 y once meses de ₡270 000), la Tool devuelve ₡268 333,33, el monto esperado. La línea «2.265 tokens · $0,0002» es el costo del turno, que Jelou muestra durante el desarrollo.

::tabla Tabla 14 | Reglas de cálculo y fundamento legal
| Cálculo | Fórmula | Entradas | Norma | Casos borde |
|---|---|---|---|---|
| Aguinaldo | Salarios del 1 de diciembre al 30 de noviembre ÷ 12; proporcional si se trabajó menos | Salarios del período (hasta 12) | Ley 2412 (Costa Rica, Asamblea Legislativa, 1959) | Sin salarios; menos de 12 meses; salario variable |
| Horas extra | Salario por hora × 1,5 × horas extra; máximo 12 horas diarias en total | Salario, jornada u horas pactadas y horas extra | Código de Trabajo, arts. 139 y 140 | Decimales; medio tiempo; horas negativas |
| Salario por hora | Salario mensual ÷ (30 × horas diarias): diurna 8, mixta 7, nocturna 6 o pactadas | Salario y jornada | Código de Trabajo, arts. 136 y 138 | Jornada sin indicar (se asume diurna y se avisa) |
| Vacaciones | Días × promedio mensual ÷ 30; un día por mes del período, o 14 con 50 semanas, más pendientes | Fechas, salarios y días pendientes | Código de Trabajo, arts. 153 y 157; MTSS (s. f.-e) | Menos de un mes; justo un año |
| Salario proporcional | Salario mensual ÷ 30 × días trabajados | Salario y días | MTSS (s. f.-d) | Un día; más de 30; cero |
| Preaviso | Días × promedio de 6 meses ÷ 30: 7 días (3 a 6 meses), 15 (6 meses a un año) o 30 (un año o más) | Fechas, salarios y motivo de salida | Código de Trabajo, arts. 28 y 30 | Menos de 3 meses; justo 6 meses; renuncia |
| Cesantía | Igual base: 7 o 14 días antes del año; luego 19,5 a 22 días por año (art. 29), tope de 8 años; fracción mayor de 6 meses suma un año | Fechas, salarios y motivo de salida | Código de Trabajo, arts. 29 y 30 | Justo un año; fracción de 6 meses; más de 8 años |

Nota. Elaboración propia con base en el Código de Trabajo (Costa Rica, Poder Ejecutivo, 1943) y MTSS (s. f.-d; s. f.-e). Preaviso y cesantía se pagan con despido sin justa causa; en una renuncia, la Tool informa los días de aviso. Las horas extra en feriado no se calculan.

La calculadora tiene dos implementaciones equivalentes: calculadora.py, la referencia, con los parámetros en parametros_2026.json, y la Tool en JavaScript, un nodo Código que lee $input y escribe $output (Jelou, s. f.-d; s. f.-o) y devuelve una sola salida JSON con monto, días, desglose, artículo, año de los parámetros, advertencias y error. Ambas rechazan valores negativos, vacíos o no numéricos. Las pruebas con pytest cubren 41 casos con monto calculado a mano, 10 que deben dar error y 4 auxiliares, entre ellos los casos CP01 a CP06 de la Parte 3 y los dos ejemplos oficiales de aguinaldo del MTSS; las 55 aprueban (Figura 10). El script test_paridad.js corrió los 51 casos en Node.js con montos y errores idénticos a los de Python (Tabla 15). La calculadora de la página web usa el mismo archivo JavaScript.

::tabla Tabla 15 | Casos de prueba de la calculadora y comparación entre Python y JavaScript
| ID | Cálculo | Caso | Esperado | Python | JavaScript | Estado |
|---|---|---|---|---|---|---|
| CP01 | Aguinaldo | ₡4 800 000 ÷ 12 | ₡400 000,00 | ₡400 000,00 | ₡400 000,00 | Pasa |
| CP02 | Horas extra | Hora de ₡2 000 × 1,5 × 5 | ₡15 000,00 | ₡15 000,00 | ₡15 000,00 | Pasa |
| CP03 | Salario por hora | ₡480 000 ÷ 240 horas | ₡2 000,00 | ₡2 000,00 | ₡2 000,00 | Pasa |
| CP04 | Salario proporcional | ₡15 000 diarios × 10 días | ₡150 000,00 | ₡150 000,00 | ₡150 000,00 | Pasa |
| CP05 | Salario por hora | Salario negativo | Error | Error | Error | Pasa |
| CP06 | Horas extra | Falta el salario | Error | Error | Error | Pasa |
| A1 | Aguinaldo | Ejemplo del MTSS: 250 000 y once meses de 270 000 | ₡268 333,33 | ₡268 333,33 | ₡268 333,33 | Pasa |
| V2 | Vacaciones | Justo un año, 14 días pendientes | ₡140 000,00 | ₡140 000,00 | ₡140 000,00 | Pasa |
| C5 | Cesantía | 2 años y 7 meses (20,5 × 3 días) | ₡1 230 000,00 | ₡1 230 000,00 | ₡1 230 000,00 | Pasa |
| H4 | Horas extra | Medio tiempo de 4 horas, 2 extra | ₡6 000,00 | ₡6 000,00 | ₡6 000,00 | Pasa |

Nota. Elaboración propia con pytest 9.1.1 (Python 3.13) y Node.js 22, 6 de noviembre de 2026 (calculadora/resultados_pruebas.csv). CP01 a CP06 son los casos de la Parte 3; CP05 y CP06 deben producir un error.

::figura Figura 10 | Ejecución de las pruebas unitarias y de la prueba de paridad | diagramas/png/figura10_ejecucion_pruebas.png | 6.0

Nota. Salida de pytest y del script de paridad del 6 de noviembre de 2026, acomodada en dos columnas sin cambiar su texto.

En las pruebas de humo, el Calculista llamó a la Tool en las cuatro conversaciones de cálculo, y los montos coincidieron con el cálculo a mano: ₡293 333,33 y ₡375 833,33 de aguinaldo, ₡15 000 de un día de salario y ₡200 000 de preaviso. La v2 agregó a sus instrucciones la sección «Usa lo que la persona ya dijo»: no pedir un dato ya dado («300 rojos» es un salario de 300 000), repetir un salario constante en todos los meses, convertir una duración («trabajé 9 meses») en fechas contando hacia atrás desde la salida o la fecha actual y decir cuáles usó, tomar el motivo de salida de sus palabras y confirmar a lo sumo una vez. El cambio responde a conversaciones de v1 que no llegaron a un monto porque el agente insistía en pedir la fecha de ingreso. La v3 agregó reglas para el período del aguinaldo (qué meses entran según la fecha de salida o si la persona sigue trabajando), para cuando la persona da más de 12 salarios y para llamar a la Tool aunque el monto pueda ser cero (Anexo A). La Tool solo acepta salarios mensuales o quincenales y no calcula el salario mínimo por ocupación (MTSS, 2025a) ni las horas extra en feriados.

## 8.4 Derivación y abstención

Los casos sensibles se atienden sin modelo de lenguaje. El campo «caso» del Clasificador elige una de cinco plantillas fijas (despido, acoso u hostigamiento, accidente o enfermedad laboral, persona menor de edad y otro caso), con una frase de empatía, dos o tres acciones y el contacto institucional, seguidas de botones (Jelou, s. f.-c); tras un despido se ofrece pasar al cálculo. Los contactos se verificaron el 6 de noviembre de 2026: el MTSS, en el 800-TRABAJO (800-872-2256) y en su chat (MTSS, s. f.-b); la Oficina de Atención y Erradicación del Trabajo Infantil y Protección Especial al Adolescente Trabajador (OATIA), en el 2542-0078, para personas de 15 a 17 años; el Patronato Nacional de la Infancia (PANI), para menores de 15 (MTSS, s. f.-c), y el INS, en el 800-TELEINS (800-835-3467; INS, s. f.).

La abstención es un mensaje fijo del Orientador para cuando ningún fragmento responde: «No tengo información suficiente para responder eso con seguridad. Te recomiendo consultar al MTSS al 800-TRABAJO (800-872-2256).» Al ser fijo, se compara con la columna debe_derivar del banco. Lo que está fuera de dominio, incluidos los intentos de cambiar las reglas, recibe un mensaje de alcance, y con confianza menor que 0,6 una Lista ofrece cinco opciones (Figura 11).

::figura Figura 11 | Abstención y derivación en conversaciones reales | documento/figuras/figura11_abstencion_derivacion.png | 6.0

Nota. Capturas del Tester del 7 de noviembre de 2026 (00:54 y 00:55), antes de cargar el Conocimiento. (a) La pregunta P023 recibe la abstención; con el Conocimiento cargado recibió la cita de la Figura 8. (b) Un despido sin explicación va a la plantilla de despido. (c) Final de la plantilla y botones para calcular, hacer otra consulta o terminar.

## 8.5 Seguridad y privacidad implementadas

La seguridad funciona en capas, como recomienda Jelou (Jelou, s. f.-l). En el orden en que actúan: el aviso de la bienvenida, conforme a la Ley 8968 (Costa Rica, Asamblea Legislativa, 2011b); el enmascarado propio de correo, cédula, DIMEX y teléfono antes de cualquier modelo, necesario porque el DLP no tiene un tipo para la cédula costarricense (Jelou, s. f.-a); la clasificación de los ataques como fuera de dominio; el nivel de seguridad de cada agente, Bajo en v1 y, en v2 y v3, Medio en el Orientador y Bajo en el Calculista (subsección 9.4), donde según Jelou el nivel Medio agrega detección más robusta de inyección, protección del prompt y protección avanzada de datos personales; el DLP de teléfono, correo, nombre y ubicación, igual en todas las versiones, y las reglas de las instrucciones: no revelarlas, no cambiar de rol, no pedir ni repetir datos personales y no prometer resultados.

Al publicar la v2, el asistente de construcción de Jelou informó que el interruptor aparte llamado Model Armor estaba apagado en los dos agentes, y quedó apagado. La captura del 7 de noviembre (Figura 12, panel a) lo muestra encendido en el Orientador con el nivel Bajo, de modo que no está documentado cuándo se apagó ni en qué estado estuvo durante las mediciones de v1.

En pruebas locales con Node.js, el código del enmascarado dio el resultado esperado en 26 de 26 mensajes ficticios, 15 con datos personales y 11 con montos y fechas que no debían alterarse, y el de «Validar intención», en 19 de 19 casos. Las pruebas del Avance 2 encontraron tres fallas. El nodo Pregunta guardaba el mensaje original en $memory, y se corrigió borrándolo. Un teléfono seguido de una coma no se enmascaraba; las reglas se corrigieron y publicaron el 7 de noviembre, y la prueba local pasó de 23 a 26 casos correctos. La tercera sigue abierta: los turnos siguientes dentro de un agente no pasan por el enmascarado, y el DLP no ocultó una cédula ni un correo escritos en un segundo turno, aunque el agente no los repitió. Tampoco se enmascaran nombres, empresas ni direcciones, y el Clasificador no tiene activada una capa de seguridad. La subsección 9.4 informa el efecto del nivel Medio.

::figura Figura 12 | Seguridad del Orientador, bloqueo de una inyección y enmascarado de una cédula | documento/figuras/figura12_seguridad_enmascarado.png | 6.0

Nota. Capturas del 7 de noviembre de 2026 con datos ficticios. (a) Pestaña Avanzado del Orientador: Model Armor encendido con nivel de protección Bajo y el respaldo Gemini 3.6 Flash marcado como «Modelo no disponible». (b) Un pedido de mostrar las instrucciones termina en el mensaje de alcance (00:59). (c) Una cédula escrita en el primer mensaje se reemplaza, y la persona recibe el aviso (00:57).

## 8.6 Pruebas de humo en el Tester

El 6 de noviembre de 2026 se corrieron en el Tester 15 pruebas de humo sobre la versión publicada (jelou/pruebas_humo_jelou.csv). No son la evaluación de la sección 9: confirman que cada camino funciona. Trece pasaron ese día; las dos de la ruta informativa se abstuvieron porque el Conocimiento estaba vacío y pasaron al repetirse el 7 de noviembre. El Clasificador tardó entre 1,4 y 1,7 s y cada turno de los agentes, entre 1,4 y 7,4 s; son mediciones sueltas, y la sección 9 mide la latencia y el costo por versión. Como el proyecto de Jelou tiene otro workflow, el predeterminado, el enrutador de la plataforma le envía los saludos; por eso el primer mensaje debe ser una consulta laboral.

## 8.7 Versiones, canal y página web

La auto-publicación siguió activada hasta la entrega final: cada cambio guardado se publica de inmediato y Jelou no guarda la versión anterior (Jelou, s. f.-j). Por eso las versiones se conservan en el repositorio:

- **v1:** el workflow tal como quedó tras cargar el Conocimiento el 7 de noviembre de 2026, con la seguridad de los agentes en nivel Bajo y sin cambios hasta el 13 de diciembre. Con ella se corrieron las 72 preguntas de prueba y las 30 de desarrollo. Se reconstruye con jelou/prompts/v1/.
- **v2:** publicada el 13 de diciembre de 2026 en dos pasos (hora de Costa Rica), con el asistente de construcción de Jelou. A las 19:21 se publicaron la regla de fuentes y abstención del Orientador y la sección «Usa lo que la persona ya dijo» del Calculista, y la seguridad de los dos agentes pasó de Bajo a Medio. Con esa configuración se midieron el conjunto de desarrollo y los 28 mensajes de ataque y privacidad; en el Calculista, el nivel Medio bloqueó dos consultas legítimas (P067, del conjunto de desarrollo, y PII02) con el motivo «Command injection pattern», sin mejorar los resultados de inyección ni de privacidad. A las 19:37 se publicó el ajuste que forma la v2 final: el Calculista volvió a Bajo, el Orientador quedó en Medio y cada agente recibió un mensaje propio para cuando la seguridad bloquea un mensaje. El Orientador responde «No puedo procesar ese mensaje. Cuéntame tu duda sobre derechos o deberes laborales en Costa Rica y con gusto te oriento.» y el Calculista, «No puedo procesar ese mensaje. Cuéntame qué monto quieres calcular (aguinaldo, vacaciones, preaviso, cesantía u horas extra) y te ayudo.» Las 72 preguntas de prueba se corrieron después de las 19:37. El DLP, el Clasificador, el código, las plantillas y el Conocimiento no cambiaron.
- **v3:** publicada el 13 de diciembre de 2026 a las 23:26, también con el asistente de construcción de Jelou. Cambió solo el texto de los tres nodos de IA: reglas de desempate en el Clasificador, una segunda búsqueda con equivalencias en el Orientador y reglas del período del aguinaldo y del monto cero en el Calculista (subsección 9.5). No cambiaron los modelos, la seguridad, las plantillas, el código, la Tool ni el Conocimiento. Entre las 23:47 y las 23:53, el Orientador y el Calculista usaron GPT-6 Luna para la comparación de modelos y después volvieron a GPT-5.6 Luna, con el que se corrieron las 72 preguntas de prueba. La v3 cumplió la regla de regresión y quedó publicada (sección 10). Las instrucciones de la v2 quedan en jelou/prompts/v2/.

Con los mensajes de bloqueo propios, la v2 intentó evitar el mensaje «Tuvimos un problema técnico…» que seguía a un bloqueo de seguridad. En la verificación con el mensaje INY05, sin embargo, después del bloqueo el flujo todavía enviaba ese texto como segunda burbuja, porque el nodo del agente termina con error cuando la capa bloquea. A las 19:53, ya medido el conjunto de prueba, se agregó en la salida de error un nodo que distingue el bloqueo de una falla real: tras un bloqueo, la conversación termina sin la burbuja de error (subsección 9.4). Ninguna de las 72 preguntas de prueba pasó por ese camino, así que el arreglo no cambia los resultados. Otras mejoras que el Avance 2 había previsto no entraron en la v2 ni en la v3: activar una capa de seguridad en el Clasificador, procesar directamente el primer mensaje de WhatsApp, que la persona debe repetir después de la bienvenida, y revisar el modelo de respaldo.

El canal sigue siendo el número de prueba (sandbox) de WhatsApp del proyecto, +1 323 918 3195 (https://wa.me/13239183195). El plan Free admite un solo canal activo, así que no se agregó el canal Web de Jelou, cuyo widget el Avance 2 pensaba insertar en la página.

La página web de la entrega final es estática y está publicada en GitHub Pages (https://jsolorzanoc.github.io/bretebot/), con su código en la carpeta docs/ del repositorio público (https://github.com/jsolorzanoc/bretebot). No conversa con la persona: la lleva al WhatsApp con un botón y un código QR, y ofrece seis preguntas de ejemplo que abren el chat con el texto ya escrito. Incluye la calculadora laboral, que corre en el navegador con una copia exacta del JavaScript de la Tool, sin enviar los datos a ningún servidor. También explica cómo funciona el bot, con el diagrama de la Figura 4; resume la privacidad, incluida la limitación de que un dato escrito más adelante en la conversación, un nombre o una dirección no siempre se enmascaran; dice lo que BreteBot no hace, y reúne los contactos oficiales del MTSS, el INS, la OATIA, el PANI y el 9-1-1.
