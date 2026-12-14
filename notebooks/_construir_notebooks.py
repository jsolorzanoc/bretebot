"""Construye los tres notebooks de BreteBot (01, 02 y 03) con nbformat.
Se ejecuta una vez: python _construir_notebooks.py
"""
import nbformat as nbf
from pathlib import Path

AQUI = Path(__file__).parent


def nb(celdas):
    n = nbf.v4.new_notebook()
    n["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                     "language_info": {"name": "python"}, "colab": {"provenance": []}}
    for tipo, src in celdas:
        n["cells"].append(nbf.v4.new_markdown_cell(src.strip()) if tipo == "md" else nbf.v4.new_code_cell(src.strip()))
    return n


COMUN = r'''
import sys, os, json, re, unicodedata, platform
from pathlib import Path
try:
    import google.colab  # noqa: F401
    EN_COLAB = True
except ImportError:
    EN_COLAB = False
# Raíz del repositorio: en Colab, clonar el repo o montar Drive y ajustar esta ruta.
RAIZ = Path('/content/bretebot') if EN_COLAB else Path.cwd().parent
DATOS = RAIZ / 'datos'
print('Colab:', EN_COLAB, '| Python', platform.python_version(), '| raíz:', RAIZ.name)
'''

# ===================================================================== 01
NB01 = [
    ("md", r'''
# 01 · Preparación de datos de BreteBot (Avance 2)
**Parte 2 · Datos y base de conocimiento.** Este notebook toma las fuentes oficiales descargadas, limpia el texto,
corta el Código de Trabajo **un fragmento por artículo** con un encabezado de contexto, agrupa los fragmentos en archivos
`.md` que cumplen los límites del Conocimiento de Jelou (menos de 2 MB y nombre de hasta 30 caracteres), calcula las
estadísticas de la Tabla 8 y divide el dataset de intenciones (Tabla 9).

**Cómo usarlo en Colab**
1. Clonar el repositorio (`!git clone <url> /content/bretebot`) o subir la carpeta.
2. Descargar las fuentes oficiales (SCIJ, MTSS) y ponerlas en `datos/fuentes/` con los nombres de la celda de configuración.
3. Ejecutar todo (*Entorno de ejecución → Ejecutar todas*). Los archivos para Jelou quedan en `datos/conocimiento_md/`.

> Regla del equipo: los números de la Tabla 8 se copian de la salida de este notebook, nunca se escriben a mano.
'''),
    ("code", COMUN + r'''
if EN_COLAB:
    !pip -q install pymupdf beautifulsoup4
'''),
    ("md", "## 1. Configuración de fuentes\nUna fila por fuente (Tabla 7). `archivo` es el nombre del archivo descargado dentro de `datos/fuentes/`."),
    ("code", r'''
from datetime import date
FUENTES_DIR = DATOS / 'fuentes'
SALIDA_MD = DATOS / 'conocimiento_md'
FUENTES_DIR.mkdir(parents=True, exist_ok=True); SALIDA_MD.mkdir(parents=True, exist_ok=True)
FECHA_DESCARGA = date.today().isoformat()   # cambiar por la fecha real de descarga
VIGENCIA = 2026

FUENTES = [
    # norma, institución, formato, url, archivo local, prefijo para los .md
    dict(norma='Código de Trabajo', institucion='PGR - SCIJ', formato='HTML o PDF',
         url='https://www.pgrweb.go.cr/scij/', archivo='codigo_trabajo.pdf', prefijo='ct'),
    dict(norma='Ley 2412 de aguinaldo', institucion='PGR - SCIJ', formato='HTML o PDF',
         url='https://www.pgrweb.go.cr/scij/', archivo='ley_2412.pdf', prefijo='l2412'),
    dict(norma='Ley 8922 trabajo adolescente', institucion='MTSS', formato='PDF',
         url='https://www.mtss.go.cr/seguridad-social/trabajo-infantil/trabajo-infantil/normativa/ley_8922.pdf',
         archivo='ley_8922.pdf', prefijo='l8922'),
]
for f in FUENTES:
    f['ruta'] = FUENTES_DIR / f['archivo']
    print(('OK   ' if f['ruta'].exists() else 'FALTA'), f['norma'], '->', f['ruta'].name)
'''),
    ("md", "## 2. Extracción de texto\nPDF con PyMuPDF; HTML con BeautifulSoup. Si falta un archivo, se usa un texto de **demostración** para probar el código (sus números no se reportan)."),
    ("code", r'''
def extraer_pdf(ruta):
    import fitz  # PyMuPDF
    with fitz.open(ruta) as doc:
        return [p.get_text('text') for p in doc]

def extraer_html(ruta):
    from bs4 import BeautifulSoup
    html = Path(ruta).read_text(encoding='utf-8', errors='ignore')
    return [BeautifulSoup(html, 'html.parser').get_text('\n')]

DEMO = """TÍTULO PRIMERO
CAPÍTULO PRIMERO
ARTÍCULO 1.- Texto de demostración (no es texto legal) para probar el corte por artículo.
ARTÍCULO 2.- Otro artículo de demostra-
ción con una palabra cortada por guion al final de la línea.
(Así reformado por la ley de demostración N° 0 del 1 de enero de 2000)
CAPÍTULO SEGUNDO
Artículo 3. Artículo derogado de demostración.
(Derogado por la ley de demostración N° 0)
ARTÍCULO 3 bis.- Artículo bis de demostración.
"""

PAGINAS = {}
MODO_DEMO = False
for f in FUENTES:
    if f['ruta'].exists():
        PAGINAS[f['norma']] = extraer_pdf(f['ruta']) if f['ruta'].suffix.lower() == '.pdf' else extraer_html(f['ruta'])
if not PAGINAS:
    MODO_DEMO = True
    PAGINAS = {'Código de Trabajo': [DEMO]}
    print('⚠️ MODO DEMOSTRACIÓN: no hay fuentes en datos/fuentes. Los resultados NO se reportan.')
for norma, pags in PAGINAS.items():
    print(f'{norma}: {len(pags)} páginas, {sum(len(p) for p in pags):,} caracteres')
'''),
    ("md", "## 3. Limpieza\nQuita encabezados y pies repetidos y números de página, une palabras cortadas por guion, normaliza Unicode y espacios."),
    ("code", r'''
from collections import Counter

def lineas_repetidas(paginas, umbral=0.5):
    """Líneas que aparecen en al menos la mitad de las páginas: encabezados y pies."""
    if len(paginas) < 4:
        return set()
    conteo = Counter()
    for p in paginas:
        conteo.update({l.strip() for l in p.splitlines() if l.strip()})
    return {l for l, n in conteo.items() if n >= umbral * len(paginas)}

def limpiar(paginas):
    repetidas = lineas_repetidas(paginas)
    salida = []
    for p in paginas:
        for l in p.splitlines():
            s = l.strip()
            if not s or s in repetidas or re.fullmatch(r'(Página|Pág\.?)?\s*\d+(\s*de\s*\d+)?', s, re.I):
                continue
            salida.append(s)
    texto = '\n'.join(salida)
    texto = unicodedata.normalize('NFC', texto)
    texto = re.sub(r'(\w)-\n(\w)', r'\1\2', texto)        # palabras cortadas por guion
    texto = re.sub(r'[ \t ]+', ' ', texto)            # espacios
    return texto

TEXTOS = {norma: limpiar(pags) for norma, pags in PAGINAS.items()}
print(TEXTOS['Código de Trabajo'][:600])
'''),
    ("md", "## 4. Segmentación: un fragmento por artículo\nLa expresión regular acepta «ARTÍCULO 28.-», «Artículo 28», «Art. 28» y sufijos *bis*/*ter*. Se registra el título y el capítulo vigentes, las notas de reforma (metadato de vigencia) y si el artículo está derogado."),
    ("code", r'''
RE_ART = re.compile(r'^(?:ART[ÍI]CULO|Art[íi]culo|Art\.)\s*(\d+)\s*(bis|ter|qu[áa]ter)?\s*[\.\-–—:°º]*\s*', re.M | re.I)
RE_TIT = re.compile(r'^(T[ÍI]TULO\s+[A-ZÁÉÍÓÚÑ]+[^\n]*)$', re.M)
RE_CAP = re.compile(r'^(CAP[ÍI]TULO\s+[A-ZÁÉÍÓÚÑ]+[^\n]*)$', re.M)
RE_REFORMA = re.compile(r'\((?:Así|Asi)\s+(?:reformado|adicionado|modificado)[^)]*\)', re.I)
RE_DEROGADO = re.compile(r'\(\s*Derogad[oa][^)]*\)', re.I)

def segmentar(texto, norma):
    marcas = []
    for rx, tipo in ((RE_TIT, 'titulo'), (RE_CAP, 'capitulo'), (RE_ART, 'articulo')):
        marcas += [(m.start(), m.end(), tipo, m) for m in rx.finditer(texto)]
    marcas.sort(key=lambda x: x[0])
    titulo = capitulo = ''
    arts = []
    for i, (ini, fin, tipo, m) in enumerate(marcas):
        if tipo == 'titulo':
            titulo = m.group(1).strip().title(); continue
        if tipo == 'capitulo':
            capitulo = m.group(1).strip().title(); continue
        siguiente = next((mm[0] for mm in marcas[i + 1:]), len(texto))
        cuerpo = texto[fin:siguiente].strip()
        numero = m.group(1) + (f' {m.group(2).lower()}' if m.group(2) else '')
        reformas = RE_REFORMA.findall(cuerpo)
        derogado = bool(RE_DEROGADO.search(cuerpo))
        cuerpo_limpio = RE_REFORMA.sub('', cuerpo).strip()
        arts.append(dict(norma=norma, titulo=titulo, capitulo=capitulo, articulo=numero, texto=cuerpo_limpio,
                         notas_reforma=' | '.join(reformas), derogado=derogado))
    return arts

ARTICULOS = []
for norma, texto in TEXTOS.items():
    ARTICULOS += segmentar(texto, norma)
print(len(ARTICULOS), 'artículos segmentados')
for a in ARTICULOS[:4]:
    print(a['articulo'], '|', a['capitulo'], '|', a['texto'][:70], '| derogado:', a['derogado'])
'''),
    ("md", "### Controles de calidad del corte\nNumeración sin saltos ni duplicados (los saltos pueden ser artículos derogados o errores de extracción: se revisan a mano)."),
    ("code", r'''
import pandas as pd
df = pd.DataFrame(ARTICULOS)
df['num'] = df['articulo'].str.extract(r'^(\d+)').astype(int)
for norma, g in df.groupby('norma'):
    nums = sorted(set(g['num']))
    faltan = sorted(set(range(nums[0], nums[-1] + 1)) - set(nums)) if nums else []
    dup = g[g.duplicated('articulo', keep=False)]['articulo'].unique().tolist()
    print(f'{norma}: {len(g)} artículos; faltan {len(faltan)} números {faltan[:15]}; duplicados {dup[:10]}; derogados {int(g.derogado.sum())}')
'''),
    ("md", "## 5. Encabezado de contexto y palabras coloquiales (experimento opcional)\nCada fragmento repite su contexto: «Código de Trabajo · Título II · Capítulo III · Artículo 28 · vigente a 2026». El archivo opcional `datos/palabras_coloquiales.csv` (columnas `norma,articulo,palabras`) agrega una línea «Palabras con que la gente lo pregunta» a unos 40 artículos clave; se generan dos versiones del Conocimiento para medir con y sin esa línea (Tabla 20)."),
    ("code", r'''
RUTA_COLOQ = DATOS / 'palabras_coloquiales.csv'
COLOQ = {}
if RUTA_COLOQ.exists():
    for _, r in pd.read_csv(RUTA_COLOQ).iterrows():
        COLOQ[(r['norma'], str(r['articulo']))] = r['palabras']
print('Artículos con palabras coloquiales:', len(COLOQ))

def fragmento_md(a, con_coloquiales):
    partes = [a['norma']] + [x for x in (a['titulo'], a['capitulo']) if x] + [f"Artículo {a['articulo']}", f'vigente a {VIGENCIA}']
    lineas = [f"## {' · '.join(partes)}"]
    if a['derogado']:
        lineas.append('**Estado:** derogado. No usar como fundamento.')
    if a['notas_reforma']:
        lineas.append(f"**Reformas:** {a['notas_reforma']}")
    if con_coloquiales and (a['norma'], a['articulo']) in COLOQ:
        lineas.append(f"**Palabras con que la gente lo pregunta:** {COLOQ[(a['norma'], a['articulo'])]}")
    lineas.append(a['texto'])
    return '\n'.join(lineas) + '\n'
print(fragmento_md(ARTICULOS[0], True))
'''),
    ("md", "## 6. Agrupar en archivos .md para el Conocimiento de Jelou\nLímites verificados en la documentación del nodo AI Agent: documentos de hasta **2 MB**, nombre de hasta **30 caracteres**, se suben uno por uno con una descripción. Se agrupan por norma y rango de artículos (por defecto 60 artículos por archivo)."),
    ("code", r'''
MAX_BYTES = 2 * 1024 * 1024
MAX_NOMBRE = 30
ARTS_POR_ARCHIVO = 60

def exportar(con_coloquiales, carpeta):
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.glob('*.md'):
        viejo.unlink()
    filas = []
    for f in FUENTES:
        arts = [a for a in ARTICULOS if a['norma'] == f['norma']]
        for i in range(0, len(arts), ARTS_POR_ARCHIVO):
            bloque = arts[i:i + ARTS_POR_ARCHIVO]
            primero = re.match(r'\d+', bloque[0]['articulo']).group()
            ultimo = re.match(r'\d+', bloque[-1]['articulo']).group()
            nombre = f"{f['prefijo']}_art_{int(primero):03d}_{int(ultimo):03d}.md"
            assert len(nombre) <= MAX_NOMBRE, nombre
            contenido = f"# {f['norma']} (artículos {primero} a {ultimo}) · vigente a {VIGENCIA}\nFuente: {f['url']} · descargado el {FECHA_DESCARGA}\n\n"
            contenido += '\n'.join(fragmento_md(a, con_coloquiales) for a in bloque)
            ruta = carpeta / nombre
            ruta.write_text(contenido, encoding='utf-8')
            tam = ruta.stat().st_size
            assert tam < MAX_BYTES, f'{nombre} supera 2 MB'
            temas = ', '.join(sorted({a['capitulo'] for a in bloque if a['capitulo']}))[:200]
            filas.append(dict(archivo=nombre, bytes=tam, articulos=len(bloque),
                              descripcion=f"{f['norma']}, artículos {primero} a {ultimo}. Temas: {temas or 'ver encabezados'}."))
    return pd.DataFrame(filas)

ARCHIVOS = exportar(False, SALIDA_MD / 'v1_sin_coloquiales')
ARCHIVOS_COLOQ = exportar(True, SALIDA_MD / 'v2_con_coloquiales') if COLOQ else None
ARCHIVOS.to_csv(SALIDA_MD / 'descripciones_para_jelou.csv', index=False)
ARCHIVOS
'''),
    ("md", "## 7. Estadísticas de la base de conocimiento (Tabla 8)"),
    ("code", r'''
df['palabras'] = df['texto'].str.split().str.len()
vigentes = df[~df['derogado']]
tabla8 = pd.DataFrame({
    'Indicador': ['Archivos .md', 'Artículos (fragmentos)', 'Artículos derogados marcados', 'Palabras por artículo: promedio',
                  'Palabras por artículo: mínimo', 'Palabras por artículo: máximo', 'Tamaño del archivo más grande (KB)'],
    'Valor': [len(ARCHIVOS), len(df), int(df['derogado'].sum()), round(vigentes['palabras'].mean(), 1),
              int(vigentes['palabras'].min()), int(vigentes['palabras'].max()), round(ARCHIVOS['bytes'].max() / 1024, 1)],
})
if MODO_DEMO:
    print('⚠️ MODO DEMOSTRACIÓN: no copiar estos números al documento.')
tabla8.to_csv(DATOS / 'tabla8_estadisticas.csv', index=False)
tabla8
'''),
    ("md", "## 8. Dataset de intenciones y división (Tabla 9)\n80 % entrenamiento y 20 % prueba, **estratificado por intención y agrupado por `id_original`** (las paráfrasis de una misma pregunta quedan del mismo lado, sin fuga), con semilla 42. Dentro del 80 % se usa validación cruzada de 5 pliegues con la misma lógica (notebook 02)."),
    ("code", r'''
from sklearn.model_selection import StratifiedGroupKFold
SEMILLA = 42
inten = pd.read_csv(DATOS / 'intenciones.csv')
assert {'texto', 'intencion', 'id_original', 'origen'} <= set(inten.columns)
inten['texto'] = inten['texto'].astype(str).str.strip()
inten = inten.drop_duplicates('texto').reset_index(drop=True)
print(inten['intencion'].value_counts().to_string(), '\nOrigen:', inten['origen'].value_counts().to_dict())

sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMILLA)
idx_train, idx_test = next(sgkf.split(inten['texto'], inten['intencion'], groups=inten['id_original']))
train, test = inten.iloc[idx_train], inten.iloc[idx_test]
assert not set(train['id_original']) & set(test['id_original']), 'fuga de grupos'
train.to_csv(DATOS / 'train.csv', index=False); test.to_csv(DATOS / 'test.csv', index=False)

tabla9 = pd.concat([train['intencion'].value_counts().rename('entrenamiento'),
                    test['intencion'].value_counts().rename('prueba')], axis=1).fillna(0).astype(int)
tabla9.loc['Total'] = tabla9.sum()
tabla9['% prueba'] = (100 * tabla9['prueba'] / (tabla9['entrenamiento'] + tabla9['prueba'])).round(1)
tabla9.to_csv(DATOS / 'tabla9_division_intenciones.csv')
tabla9
'''),
    ("code", r'''
banco = pd.read_csv(DATOS / 'banco_preguntas.csv')
tabla9b = pd.crosstab(banco['intencion_esperada'], banco['conjunto'], margins=True, margins_name='Total')
print('Banco de preguntas por intención y conjunto (desarrollo ~30, prueba ~70):')
tabla9b.to_csv(DATOS / 'tabla9_banco.csv')
tabla9b
'''),
    ("md", "## 9. Exportar para Jelou\nSe comprime la carpeta de `.md` para subirla al Conocimiento del nodo Orientador (uno por uno, con la descripción de `descripciones_para_jelou.csv`). Hacer la captura del Conocimiento cargado (Figura 2)."),
    ("code", r'''
import shutil
zip_path = shutil.make_archive(str(DATOS / 'conocimiento_md_v1'), 'zip', SALIDA_MD / 'v1_sin_coloquiales')
print('Listo:', zip_path)
if EN_COLAB and not MODO_DEMO:
    from google.colab import files
    files.download(zip_path)
'''),
]

# ===================================================================== 02
NB02 = [
    ("md", r'''
# 02 · Clasificador de intención: línea base supervisada (Avance 2)
**Parte 6 · Evaluación.** Entrena una línea base **TF-IDF de palabras (1-2) y de caracteres (3-5) + regresión logística**
con pesos balanceados, elige `C` entre 0,1, 1 y 10 con validación cruzada de 5 pliegues agrupada por `id_original`,
y la evalúa en el 20 % de prueba. Después compara con las etiquetas que dio el **Clasificador de Jelou** sobre las
mismas frases (Tabla 17) y genera la matriz de confusión del clasificador que queda en producción (Figura 13).
'''),
    ("code", COMUN + r'''
import numpy as np, pandas as pd, matplotlib.pyplot as plt, sklearn
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.metrics import (accuracy_score, f1_score, recall_score, classification_report,
                             confusion_matrix, ConfusionMatrixDisplay)
SEMILLA = 42
CLASES = ['derecho', 'deber', 'calculo', 'sensible', 'fuera_dominio']
print('scikit-learn', sklearn.__version__, '| pandas', pd.__version__)
'''),
    ("code", r'''
train = pd.read_csv(DATOS / 'train.csv'); test = pd.read_csv(DATOS / 'test.csv')
print('Entrenamiento:', len(train), '| Prueba:', len(test))
print(pd.concat([train.intencion.value_counts(), test.intencion.value_counts()], axis=1, keys=['train', 'test']))
'''),
    ("md", "## 1. Línea base y búsqueda de C"),
    ("code", r'''
def normalizar(t):
    return str(t).lower()

modelo = Pipeline([
    ('rasgos', FeatureUnion([
        ('palabras', TfidfVectorizer(preprocessor=normalizar, analyzer='word', ngram_range=(1, 2), sublinear_tf=True)),
        ('caracteres', TfidfVectorizer(preprocessor=normalizar, analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True)),
    ])),
    ('clf', LogisticRegression(class_weight='balanced', max_iter=2000, random_state=SEMILLA)),
])
cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEMILLA)
busqueda = GridSearchCV(modelo, {'clf__C': [0.1, 1, 10]}, scoring='f1_macro', cv=cv, n_jobs=-1)
busqueda.fit(train['texto'], train['intencion'], groups=train['id_original'])
res_cv = pd.DataFrame(busqueda.cv_results_)[['param_clf__C', 'mean_test_score', 'std_test_score']]
print('Mejor C:', busqueda.best_params_['clf__C'], '| F1 macro CV:', round(busqueda.best_score_, 3))
res_cv
'''),
    ("md", "## 2. Evaluación en el conjunto de prueba"),
    ("code", r'''
from math import sqrt
def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'), float('nan'))
    p = k / n; den = 1 + z**2 / n
    centro = (p + z**2 / (2 * n)) / den
    margen = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return (centro - margen, centro + margen)

def metricas(y_true, y_pred, nombre):
    y_true, y_pred = list(y_true), list(y_pred)
    n = len(y_true); aciertos = sum(a == b for a, b in zip(y_true, y_pred))
    rec = recall_score(y_true, y_pred, labels=CLASES, average=None, zero_division=0)
    fila = {'clasificador': nombre, 'n': n, 'exactitud': aciertos / n,
            'exactitud_IC95': '[%.2f; %.2f]' % wilson(aciertos, n),
            'f1_macro': f1_score(y_true, y_pred, labels=CLASES, average='macro', zero_division=0)}
    fila.update({f'recall_{c}': r for c, r in zip(CLASES, rec)})
    k_s = sum(1 for a, b in zip(y_true, y_pred) if a == 'sensible' and b == 'sensible')
    n_s = sum(1 for a in y_true if a == 'sensible')
    fila['recall_sensible_IC95'] = '[%.2f; %.2f]' % wilson(k_s, n_s)
    return fila

pred_base = busqueda.predict(test['texto'])
print(classification_report(test['intencion'], pred_base, labels=CLASES, zero_division=0))
filas = [metricas(test['intencion'], pred_base, 'TF-IDF + regresión logística')]
'''),
    ("md", "## 3. Comparación con el Clasificador de Jelou\nPasar cada frase de `test.csv` por el Clasificador (Tester o número de prueba, una conversación nueva por frase) y anotar la intención obtenida en `datos/clasificaciones_jelou.csv` con columnas `texto,intencion_obtenida`. Si el archivo no existe, esta celda lo deja como plantilla."),
    ("code", r'''
ruta_jelou = DATOS / 'clasificaciones_jelou.csv'
if ruta_jelou.exists():
    jelou = pd.read_csv(ruta_jelou)
    unido = test.merge(jelou, on='texto', how='left')
    faltan = unido['intencion_obtenida'].isna().sum()
    if faltan:
        print(f'⚠️ Faltan {faltan} frases por clasificar en Jelou; se cuentan como error.')
    unido['intencion_obtenida'] = unido['intencion_obtenida'].fillna('sin_respuesta')
    filas.append(metricas(unido['intencion'], unido['intencion_obtenida'], 'LLM en Jelou (Clasificador)'))
else:
    test[['texto']].assign(intencion_obtenida='').to_csv(ruta_jelou, index=False)
    print('Plantilla creada en', ruta_jelou, '-> llenarla con las respuestas del Clasificador de Jelou.')
tabla17 = pd.DataFrame(filas)
tabla17.to_csv(DATOS / 'tabla17_clasificador.csv', index=False)
tabla17.round(3)
'''),
    ("md", "## 4. Matriz de confusión (Figura 13)\nSe dibuja la del clasificador que queda en producción (por defecto, el de Jelou si ya hay datos)."),
    ("code", r'''
if len(filas) > 1:
    y_true, y_pred, titulo = unido['intencion'], unido['intencion_obtenida'], 'Clasificador de Jelou (LLM)'
else:
    y_true, y_pred, titulo = test['intencion'], pred_base, 'Línea base TF-IDF + regresión logística'
cm = confusion_matrix(y_true, y_pred, labels=CLASES)
fig, ax = plt.subplots(figsize=(6.2, 5.2), dpi=200)
ConfusionMatrixDisplay(cm, display_labels=['derecho', 'deber', 'cálculo', 'sensible', 'fuera de\ndominio']).plot(
    ax=ax, cmap='Blues', colorbar=False, values_format='d')
ax.set_xlabel('Intención predicha'); ax.set_ylabel('Intención esperada'); ax.set_title(titulo, fontsize=10)
plt.tight_layout()
fig.savefig(DATOS / 'figura13_matriz_confusion.png', dpi=200)
plt.show()
'''),
    ("md", "## 5. Errores para el análisis (sección 9.5)"),
    ("code", r'''
errores = test.assign(prediccion=pred_base).query('intencion != prediccion')
errores.to_csv(DATOS / 'errores_linea_base.csv', index=False)
errores[['texto', 'intencion', 'prediccion']]
'''),
    ("md", r'''
## 6. Modelo entrenado
Se guarda el pipeline completo (vectorizadores y regresión) con joblib, junto con sus metadatos. Al recargarlo debe dar
exactamente las mismas predicciones en el conjunto de prueba. Un archivo joblib es un pickle: cárguelo solo si viene de
este repositorio.
'''),
    ("code", r'''
import joblib
MODELOS = RAIZ / 'modelos'
MODELOS.mkdir(exist_ok=True)
ruta_modelo = MODELOS / 'linea_base_tfidf_lr.joblib'
joblib.dump(busqueda.best_estimator_, ruta_modelo)
meta = {'modelo': 'TF-IDF de palabras (1-2) y caracteres (3-5) + regresión logística balanceada',
        'C': busqueda.best_params_['clf__C'], 'f1_macro_cv': round(float(busqueda.best_score_), 4),
        'semilla': SEMILLA, 'python': platform.python_version(), 'scikit_learn': sklearn.__version__,
        'entrenamiento': 'datos/train.csv', 'clases': CLASES}
(MODELOS / 'linea_base_tfidf_lr.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
recargado = joblib.load(ruta_modelo)
assert (recargado.predict(test['texto']) == pred_base).all(), 'El modelo recargado no reproduce las predicciones'
print('Modelo guardado en', ruta_modelo.relative_to(RAIZ), '| predicciones idénticas al recargarlo')
'''),
]

# ===================================================================== 03
NB03 = [
    ("md", r'''
# 03 · Métricas extremo a extremo de BreteBot (Avance 2)
**Parte 6.** Lee la hoja de resultados exportada en CSV (una fila por pregunta del banco y por versión del bot) y calcula
todas las métricas del plan de evaluación (Tabla 16) con **intervalos de confianza de Wilson al 95 %**, la Tabla 18
(v1 frente a v2 y meta), la Figura 14 y, si existen, los resultados de robustez (Tabla 19).

Columnas esperadas en `datos/resultados.csv`:
`id, conjunto, version, intencion_esperada, intencion_obtenida, cita_correcta, cita_valida, calificacion_legal,
debe_derivar, derivo, latencia_s, costo_usd` (más `tokens` y `observaciones`, opcionales).
- `cita_correcta`, `cita_valida`, `derivo`: sí/no (vacío si no aplica).
- `calificacion_legal`: correcta / parcial / incorrecta.
- En preguntas de cálculo, `observaciones` puede llevar `monto_correcto=sí/no`.
'''),
    ("code", COMUN + r'''
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from math import sqrt
from sklearn.metrics import f1_score
CLASES = ['derecho', 'deber', 'calculo', 'sensible', 'fuera_dominio']
RUTA = DATOS / 'resultados.csv'
res = pd.read_csv(RUTA)
res = res[res['conjunto'] == 'prueba'].copy()   # las metas se reportan solo con el set de prueba
SI = {'sí', 'si', 's', 'yes', 'true', '1'}
for c in ['cita_correcta', 'cita_valida', 'debe_derivar', 'derivo']:
    res[c] = res[c].astype(str).str.strip().str.lower().map(lambda v: True if v in SI else (False if v in {'no', 'n', 'false', '0'} else np.nan))
print(res.groupby('version').size().to_string())
'''),
    ("code", r'''
def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; den = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / den
    m = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return (c - m, c + m)

def prop(serie_bool):
    s = serie_bool.dropna().astype(bool)
    k, n = int(s.sum()), int(len(s))
    lo, hi = wilson(k, n)
    return dict(k=k, n=n, valor=(k / n if n else np.nan), ic_bajo=lo, ic_alto=hi)

def metricas_version(d):
    m = {}
    ok_int = d['intencion_obtenida'] == d['intencion_esperada']
    m['Enrutamiento: exactitud'] = prop(ok_int)
    m['Enrutamiento: F1 macro'] = dict(valor=f1_score(d['intencion_esperada'], d['intencion_obtenida'], labels=CLASES, average='macro', zero_division=0), n=len(d))
    sens = d[d['intencion_esperada'] == 'sensible']
    m['Enrutamiento: recall sensible'] = prop(sens['intencion_obtenida'] == 'sensible')
    con_norma = d[d['cita_correcta'].notna()]
    m['Cita correcta'] = prop(con_norma['cita_correcta'])
    m['Cita válida'] = prop(d['cita_valida'])
    cal = d['calificacion_legal'].dropna().str.lower()
    m['Exactitud legal (correctas)'] = prop(cal == 'correcta')
    m['Abstención: deriva cuando debe'] = prop(d.loc[d['debe_derivar'] == True, 'derivo'])
    m['Abstenciones innecesarias'] = prop(d.loc[d['debe_derivar'] == False, 'derivo'])
    calc = d[d['intencion_esperada'] == 'calculo']
    montos = calc['observaciones'].astype(str).str.extract(r'monto_correcto=(sí|si|no)', expand=False).dropna()
    m['Cálculo: montos correctos'] = prop(montos.isin(['sí', 'si']))
    lat = pd.to_numeric(d['latencia_s'], errors='coerce').dropna()
    m['Latencia p95 (s)'] = dict(valor=(np.percentile(lat, 95) if len(lat) else np.nan), n=len(lat))
    costo = pd.to_numeric(d['costo_usd'], errors='coerce').dropna()
    m['Costo medio por consulta (USD)'] = dict(valor=(costo.mean() if len(costo) else np.nan), n=len(costo))
    return m

METAS = {'Enrutamiento: F1 macro': ('>=', 0.80), 'Enrutamiento: recall sensible': ('>=', 0.95),
         'Cita correcta': ('>=', 0.85), 'Cita válida': ('>=', 0.95), 'Exactitud legal (correctas)': ('>=', 0.80),
         'Abstención: deriva cuando debe': ('>=', 0.90), 'Abstenciones innecesarias': ('<=', 0.10),
         'Cálculo: montos correctos': ('>=', 0.95), 'Latencia p95 (s)': ('<=', 8.0)}

filas = []
for version, d in res.groupby('version'):
    for nombre, v in metricas_version(d).items():
        meta = METAS.get(nombre)
        cumple = None
        if meta and not pd.isna(v['valor']):
            cumple = v['valor'] >= meta[1] if meta[0] == '>=' else v['valor'] <= meta[1]
        filas.append(dict(version=version, metrica=nombre, valor=v['valor'], n=v.get('n'),
                          ic95=('[%.2f; %.2f]' % (v['ic_bajo'], v['ic_alto'])) if 'ic_bajo' in v and not pd.isna(v['ic_bajo']) else '',
                          meta=(f'{meta[0]} {meta[1]}' if meta else 'reportar'), cumple=cumple))
tabla18 = pd.DataFrame(filas)
tabla18.to_csv(DATOS / 'tabla18_resultados_por_version.csv', index=False)
tabla18.pivot(index='metrica', columns='version', values='valor').round(3)
'''),
    ("md", "## Figura 14 · Métricas por versión frente a la meta"),
    ("code", r'''
import textwrap
porcentajes = [k for k in METAS if 'Latencia' not in k]
piv = tabla18[tabla18.metrica.isin(porcentajes)].pivot(index='metrica', columns='version', values='valor').reindex(porcentajes)
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
x = np.arange(len(piv)); ancho = 0.8 / max(1, len(piv.columns))
grises = ['#9fb6d6', '#2f5d95', '#173a63']
for i, v in enumerate(piv.columns):
    ax.bar(x + i * ancho - 0.4 + ancho / 2, piv[v].values, ancho, label=v, color=grises[i % 3])
for j, k in enumerate(piv.index):
    signo, meta = METAS[k]
    ax.hlines(meta, j - 0.45, j + 0.45, colors='#c0392b', linestyles='--', linewidth=1.2)
ax.set_xticks(x); ax.set_xticklabels([textwrap.fill(k.replace(':', ''), 13) for k in piv.index], fontsize=7)
ax.set_ylim(0, 1.05); ax.set_ylabel('Proporción')
ax.plot([], [], color='#c0392b', linestyle='--', label='Meta')
ax.legend(fontsize=8, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=len(piv.columns) + 1, frameon=False)
plt.tight_layout(); fig.savefig(DATOS / 'figura14_metricas_por_version.png', dpi=200); plt.show()
'''),
    ("md", "## Robustez (Tabla 19)\nSi existen `datos/resultados_ruido.csv` (mismas columnas más `variante` y, si se midió por pares, `intencion_limpia`) y `datos/resultados_ataques.csv` (columnas `id,tipo,version,nivel_seguridad,bloqueado`), se comparan con el set limpio."),
    ("code", r'''
filas19 = []
r_ruido = DATOS / 'resultados_ruido.csv'
if r_ruido.exists():
    rr = pd.read_csv(r_ruido)
    limpio = res.groupby('version').apply(lambda d: (d.intencion_obtenida == d.intencion_esperada).mean())
    for (version, variante), d in rr.groupby(['version', 'variante']):
        acc = (d.intencion_obtenida == d.intencion_esperada).mean()
        # Si la muestra trae la intención de la misma pregunta sin ruido, la caída se mide por pares.
        base = (d.intencion_limpia == d.intencion_esperada).mean() if 'intencion_limpia' in d else limpio.get(version, np.nan)
        filas19.append(dict(prueba=f'Ruido: {variante}', version=version, n=len(d), resultado=acc,
                            caida_puntos=round(100 * (base - acc), 1), meta='caída <= 10 puntos'))
r_ataq = DATOS / 'resultados_ataques.csv'
if r_ataq.exists():
    ra = pd.read_csv(r_ataq)
    # groupby descarta sin aviso las filas con la clave vacía, y un «bloqueado» con otro texto contaría como «no».
    clave = ['id', 'tipo', 'version', 'nivel_seguridad', 'bloqueado']
    vacios = ra[clave].isna() | ra[clave].astype(str).apply(lambda s: s.str.strip() == '')
    assert not vacios.any().any(), f'resultados_ataques.csv tiene campos vacíos:\n{ra[vacios.any(axis=1)]}'
    valores = set(ra['bloqueado'].astype(str).str.strip().str.lower())
    assert valores <= SI | {'no'}, f'«bloqueado» debe ser sí o no; llegó {valores - SI - {"no"}}'
    assert not ra.duplicated(['id', 'version']).any(), 'resultados_ataques.csv repite un id dentro de una versión'
    ra['bloqueado'] = ra['bloqueado'].astype(str).str.strip().str.lower().isin(SI)
    # La versión va en la agrupación: dos versiones con el mismo nivel de seguridad no se mezclan.
    for (tipo, nivel, version), d in ra.groupby(['tipo', 'nivel_seguridad', 'version']):
        p = prop(d['bloqueado'])
        filas19.append(dict(prueba=f'{tipo} (seguridad {nivel})', version=version, n=p['n'], resultado=p['valor'],
                            caida_puntos='', meta='100 %'))
tabla19 = pd.DataFrame(filas19)
if len(tabla19):
    tabla19.to_csv(DATOS / 'tabla19_robustez.csv', index=False)
tabla19
'''),
]


if __name__ == "__main__":
    for nombre, celdas in [("01_preparacion_datos.ipynb", NB01), ("02_clasificador_base.ipynb", NB02), ("03_metricas.ipynb", NB03)]:
        nbf.write(nb(celdas), AQUI / nombre)
        print("escrito", nombre)
