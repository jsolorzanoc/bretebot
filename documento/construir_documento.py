"""Genera el documento final de BreteBot en Word (APA 7) a partir de un archivo Markdown con unas pocas marcas propias.

Uso (desde la raíz del repositorio):
    python documento/construir_documento.py                      # documento/entrega_final.md -> documento/BreteBot_Entrega_Final.docx
    python documento/construir_documento.py --paginas paginas.json   # índice con números de página (ver --ayuda)

Marcas que entiende, además de párrafos de texto:
    # Título 1 · ## Título 2 · ### Título 3         (nivel 1 centrado y en negrita, como en APA 7)
    - viñeta
    ::tabla Tabla 3 | Título de la tabla           seguida de una tabla con barras | a | b | y, opcional, una línea «Nota. …»
    ::figura Figura 2 | Título | ruta.png | 6.0   seguida opcionalmente de una línea «Nota. …» (ruta relativa a la raíz)
    ::indice                                       índice generado con los títulos 1 y 2
    ::salto                                        salto de página
    ::referencias                                  los párrafos que siguen, hasta el próximo título, llevan sangría francesa
    ```                                            bloque de texto literal (instrucciones de los agentes, código)
    **negrita** y *cursiva* dentro del texto
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent.parent
DOC = Path(__file__).resolve().parent
FUENTE = 'Times New Roman'

PORTADA = {
    'titulo': 'BreteBot: Asistente conversacional con IA para jóvenes trabajadores de Costa Rica',
    'subtitulo': 'Entrega final',
    'integrantes': ['Gabriel Zamora Araya', 'Camila Cabezas Salazar', 'Yosef Zamora Solera', 'Heillyn Madriz Madrigal',
                    'Jose Ignacio Solorzano Cruz', 'Jorshan Salazar Artavia'],
    'afiliacion': 'ULACIT',
    'curso': 'Inteligencia Artificial',
    'docente': 'Jairo Antonio Rodríguez Pérez',
    'fecha': '13 de diciembre de 2026',
}


# ---------- utilidades de formato ----------

def _fuente(run, tam=12, negrita=None, cursiva=None, mono=False):
    run.font.name = 'Courier New' if mono else FUENTE
    run.font.size = Pt(tam)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(k), run.font.name)
    if negrita is not None:
        run.bold = negrita
    if cursiva is not None:
        run.italic = cursiva


def _texto_con_formato(parrafo, texto, tam=12, base_negrita=False, base_cursiva=False):
    """Agrega texto con **negrita** y *cursiva* como runs."""
    partes = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', texto)
    for parte in partes:
        if not parte:
            continue
        if parte.startswith('**') and parte.endswith('**'):
            _fuente(parrafo.add_run(parte[2:-2]), tam, negrita=True, cursiva=base_cursiva)
        elif parte.startswith('*') and parte.endswith('*') and len(parte) > 1:
            _fuente(parrafo.add_run(parte[1:-1]), tam, negrita=base_negrita, cursiva=not base_cursiva)
        else:
            _fuente(parrafo.add_run(parte), tam, negrita=base_negrita, cursiva=base_cursiva)


def _espaciado(p, doble=True, antes=0, despues=0, sangria=None, francesa=False, alineacion=None, mantener=False):
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE if doble else WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(antes)
    pf.space_after = Pt(despues)
    if sangria is not None:
        pf.first_line_indent = Inches(sangria)
    if francesa:
        pf.left_indent = Inches(0.5)
        pf.first_line_indent = Inches(-0.5)
    if alineacion is not None:
        p.alignment = alineacion
    if mantener:
        pf.keep_with_next = True


def _campo(parrafo, instruccion):
    run = parrafo.add_run()
    for tipo, texto in (('begin', None), (None, instruccion), ('separate', None), (None, '1'), ('end', None)):
        if tipo:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), tipo)
            run._element.append(el)
        elif texto == instruccion:
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = f' {instruccion} '
            run._element.append(it)
        else:
            t = OxmlElement('w:t')
            t.text = texto
            run._element.append(t)
    _fuente(run, 12)


def _sombra(celda, color):
    tcpr = celda._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tcpr.append(shd)


def _bordes_apa(tabla):
    """Tabla APA: línea arriba y abajo del encabezado y al final; sin líneas verticales."""
    tbl = tabla._element
    tblpr = tbl.tblPr
    bordes = OxmlElement('w:tblBorders')
    for lado, val in (('top', 'single'), ('bottom', 'single'), ('left', 'nil'), ('right', 'nil'),
                      ('insideH', 'single'), ('insideV', 'nil')):
        b = OxmlElement(f'w:{lado}')
        b.set(qn('w:val'), val)
        if val == 'single':
            b.set(qn('w:sz'), '4' if lado == 'insideH' else '8')
            b.set(qn('w:color'), 'BFBFBF' if lado == 'insideH' else '000000')
        bordes.append(b)
    tblpr.append(bordes)


# ---------- bloques ----------

class Constructor:
    def __init__(self, paginas: dict[str, int] | None):
        self.doc = Document()
        self.paginas = paginas or {}
        self.titulos: list[tuple[int, str]] = []
        self._configurar()

    def _configurar(self):
        s = self.doc.sections[0]
        s.page_width, s.page_height = Inches(8.5), Inches(11)
        for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
            setattr(s, m, Inches(1))
        normal = self.doc.styles['Normal']
        normal.font.name = FUENTE
        normal.font.size = Pt(12)
        normal.element.rPr.rFonts.set(qn('w:eastAsia'), FUENTE)
        for nivel in (1, 2, 3):
            st = self.doc.styles[f'Heading {nivel}']
            st.font.name = FUENTE
            st.font.size = Pt(12)
            st.font.bold = True
            st.font.italic = nivel == 3
            st.font.color.rgb = RGBColor(0, 0, 0)
            rpr = st.element.get_or_add_rPr()
            rfonts = rpr.find(qn('w:rFonts'))
            if rfonts is None:
                rfonts = OxmlElement('w:rFonts')
                rpr.append(rfonts)
            for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
                rfonts.set(qn(k), FUENTE)
            pf = st.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.keep_with_next = True
            pf.alignment = WD_ALIGN_PARAGRAPH.CENTER if nivel == 1 else WD_ALIGN_PARAGRAPH.LEFT
        # número de página arriba a la derecha (APA 7)
        cab = s.header.paragraphs[0]
        cab.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        _campo(cab, 'PAGE')

    def portada(self):
        d = self.doc
        logo = DOC / 'recursos' / 'logo_ulacit.png'
        p = d.add_paragraph()
        _espaciado(p, doble=False, despues=24, alineacion=WD_ALIGN_PARAGRAPH.CENTER)
        if logo.exists():
            p.add_run().add_picture(str(logo), width=Inches(3.6))
        lineas = [(PORTADA['titulo'], True), (PORTADA['subtitulo'], True), ('', False), ('Integrantes:', True)]
        lineas += [(n, False) for n in PORTADA['integrantes']]
        lineas += [('', False), ('Afiliación institucional:', True), (PORTADA['afiliacion'], False), ('', False),
                   ('Curso:', True), (PORTADA['curso'], False), ('', False), ('Docente:', True), (PORTADA['docente'], False),
                   ('', False), ('Fecha:', True), (PORTADA['fecha'], False)]
        for texto, negrita in lineas:
            p = d.add_paragraph()
            _espaciado(p, doble=False, despues=4, alineacion=WD_ALIGN_PARAGRAPH.CENTER)
            if texto:
                _fuente(p.add_run(texto), 12, negrita=negrita)
        self.salto()

    def salto(self):
        p = self.doc.add_paragraph()
        p.add_run().add_break(WD_BREAK.PAGE)

    def titulo(self, nivel, texto):
        h = self.doc.add_heading(level=nivel)
        _texto_con_formato(h, texto, 12, base_negrita=True, base_cursiva=(nivel == 3))
        self.titulos.append((nivel, texto))

    def parrafo(self, texto):
        p = self.doc.add_paragraph()
        if texto.startswith('Nota.'):
            _espaciado(p, doble=False, despues=12)
            _fuente(p.add_run('Nota.'), 10, cursiva=True)
            _texto_con_formato(p, texto[5:], 10)
            return
        _espaciado(p, doble=True, sangria=0.5)
        _texto_con_formato(p, texto)

    def vineta(self, texto):
        p = self.doc.add_paragraph(style='List Bullet')
        _espaciado(p, doble=True)
        _texto_con_formato(p, texto)

    def referencia(self, texto):
        p = self.doc.add_paragraph()
        _espaciado(p, doble=True, francesa=True)
        _texto_con_formato(p, texto)

    def literal(self, lineas):
        for linea in lineas:
            p = self.doc.add_paragraph()
            _espaciado(p, doble=False)
            p.paragraph_format.left_indent = Inches(0.25)
            _fuente(p.add_run(linea if linea else ' '), 8.5, mono=True)

    def rotulo(self, numero, titulo):
        p = self.doc.add_paragraph()
        _espaciado(p, doble=True, antes=6, mantener=True)
        _fuente(p.add_run(numero), 12, negrita=True)
        p = self.doc.add_paragraph()
        _espaciado(p, doble=True, mantener=True)
        _texto_con_formato(p, titulo, 12, base_cursiva=True)

    def tabla(self, numero, titulo, filas, nota):
        self.rotulo(numero, titulo)
        celdas = [[c.strip() for c in f.strip().strip('|').split('|')] for f in filas]
        celdas = [f for f in celdas if not all(re.fullmatch(r':?-{2,}:?', c) for c in f)]
        ncol = max(len(f) for f in celdas)
        t = self.doc.add_table(rows=len(celdas), cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _bordes_apa(t)
        tam = 10 if ncol <= 4 else 9
        for i, fila in enumerate(celdas):
            for j in range(ncol):
                c = t.cell(i, j)
                c.text = ''
                p = c.paragraphs[0]
                _espaciado(p, doble=False, despues=1)
                _texto_con_formato(p, fila[j] if j < len(fila) else '', tam, base_negrita=(i == 0))
                if i == 0:
                    _sombra(c, 'F2F2F2')
        # el encabezado se repite si la tabla cambia de página
        trpr = t.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement('w:tblHeader')
        th.set(qn('w:val'), 'true')
        trpr.append(th)
        if nota:
            self.parrafo(nota)
        else:
            p = self.doc.add_paragraph()
            _espaciado(p, doble=False, despues=6)

    def figura(self, numero, titulo, ruta, ancho, nota):
        self.rotulo(numero, titulo)
        p = self.doc.add_paragraph()
        _espaciado(p, doble=False, alineacion=WD_ALIGN_PARAGRAPH.CENTER, mantener=bool(nota))
        archivo = RAIZ / ruta
        if not archivo.exists():
            raise SystemExit(f'No existe la imagen de la {numero}: {ruta}')
        p.add_run().add_picture(str(archivo), width=Inches(ancho))
        if nota:
            self.parrafo(nota)

    def indice(self):
        p = self.doc.add_paragraph()
        _espaciado(p, doble=True, alineacion=WD_ALIGN_PARAGRAPH.CENTER)
        _fuente(p.add_run('Índice'), 12, negrita=True)
        self._marca_indice = len(self.doc.paragraphs)

    def completar_indice(self, titulos_doc):
        """Inserta las entradas del índice después del rótulo «Índice»."""
        ancla = self.doc.paragraphs[self._marca_indice - 1]
        for nivel, texto in reversed([t for t in titulos_doc if t[0] <= 2]):
            p = ancla.insert_paragraph_before('')
            ancla._p.addnext(p._p)
            _espaciado(p, doble=False, despues=4)
            p.paragraph_format.left_indent = Inches(0.3 * (nivel - 1))
            p.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            limpio = re.sub(r'\*', '', texto)
            pagina = self.paginas.get(limpio, '')
            _fuente(p.add_run(f'{limpio}\t{pagina}'), 12)

    def guardar(self, salida):
        # Word recalcula el campo de página al abrir
        ajustes = self.doc.settings.element
        uf = OxmlElement('w:updateFields')
        uf.set(qn('w:val'), 'false')
        ajustes.append(uf)
        self.doc.core_properties.title = PORTADA['titulo']
        self.doc.core_properties.author = 'Equipo BreteBot (ULACIT)'
        self.doc.save(salida)


def construir(fuente: Path, salida: Path, paginas):
    c = Constructor(paginas)
    c.portada()
    lineas = fuente.read_text(encoding='utf-8').splitlines()
    i, en_refs, hay_indice = 0, False, False
    while i < len(lineas):
        l = lineas[i].rstrip()
        if not l.strip():
            i += 1
            continue
        if l.startswith('```'):
            j = i + 1
            bloque = []
            while j < len(lineas) and not lineas[j].startswith('```'):
                bloque.append(lineas[j].rstrip())
                j += 1
            c.literal(bloque)
            i = j + 1
            continue
        m = re.match(r'^(#{1,3}) (.+)$', l)
        if m:
            en_refs = False
            c.titulo(len(m.group(1)), m.group(2).strip())
            i += 1
            continue
        if l.strip() == '::indice':
            c.indice()
            hay_indice = True
        elif l.strip() == '::salto':
            c.salto()
        elif l.strip() == '::referencias':
            en_refs = True
        elif l.startswith('::tabla '):
            numero, titulo = [x.strip() for x in l[8:].split('|', 1)]
            filas = []
            j = i + 1
            while j < len(lineas) and lineas[j].strip().startswith('|'):
                filas.append(lineas[j])
                j += 1
            nota = None
            while j < len(lineas) and not lineas[j].strip():
                j += 1
            if j < len(lineas) and lineas[j].startswith('Nota.'):
                nota = lineas[j].strip()
                j += 1
            c.tabla(numero, titulo, filas, nota)
            i = j
            continue
        elif l.startswith('::figura '):
            numero, titulo, ruta, ancho = [x.strip() for x in l[9:].split('|')]
            j = i + 1
            while j < len(lineas) and not lineas[j].strip():
                j += 1
            nota = None
            if j < len(lineas) and lineas[j].startswith('Nota.'):
                nota = lineas[j].strip()
                j += 1
            c.figura(numero, titulo, ruta, float(ancho), nota)
            i = j
            continue
        elif l.startswith('- '):
            c.vineta(l[2:].strip())
        elif en_refs:
            c.referencia(l.strip())
        else:
            c.parrafo(l.strip())
        i += 1
    if hay_indice:
        c.completar_indice(c.titulos)
    c.guardar(salida)
    try:
        mostrar = salida.resolve().relative_to(RAIZ)
    except ValueError:  # salida fuera del repositorio
        mostrar = salida
    print(f'{mostrar}: {len(c.titulos)} títulos')


def main():
    p = argparse.ArgumentParser(description='Genera el documento final en Word.')
    p.add_argument('--fuente', type=Path, default=DOC / 'entrega_final.md')
    p.add_argument('--salida', type=Path, default=DOC / 'BreteBot_Entrega_Final.docx')
    p.add_argument('--paginas', type=Path, help='JSON {título: página} para el índice (se obtiene del PDF exportado)')
    a = p.parse_args()
    paginas = json.loads(a.paginas.read_text(encoding='utf-8')) if a.paginas else None
    construir(a.fuente, a.salida, paginas)


if __name__ == '__main__':
    main()
