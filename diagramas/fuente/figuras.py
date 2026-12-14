"""Diagramas del Avance 2 de BreteBot (Figuras 1, 3, 4 y 6) en SVG, exportados a PNG a 2x.

Uso: python figuras.py   (requiere playwright con Chromium para exportar PNG)
Cada figura se escribe como .svg (fuente editable) y .png en ../png/.
Convención visual (igual que la guía y el Avance 1): recuadros azules = usan IA;
recuadros blancos = reglas o procesos convencionales; flechas continuas = en línea;
flechas punteadas = fuera de línea o carga de datos; línea roja punteada = frontera de confianza.
"""
from html import escape
from pathlib import Path

AQUI = Path(__file__).parent
PNG = AQUI.parent / "png"
PNG.mkdir(exist_ok=True)

FUENTE = "Inter, 'Liberation Sans', Arial, sans-serif"
C_TXT, C_SEC, C_BORDE = "#1f2328", "#4f5862", "#b9bfc7"
C_IA_FONDO, C_IA_BORDE = "#e6effa", "#2f6fc4"
C_FLECHA, C_ROJO = "#7d848d", "#c0392b"


class Lienzo:
    def __init__(self, ancho, alto):
        self.w, self.h, self.e = ancho, alto, []

    def rect(self, x, y, w, h, fondo="#fff", borde=C_BORDE, grosor=1.6, r=10, guiones=None):
        d = f' stroke-dasharray="{guiones}"' if guiones else ""
        self.e.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fondo}" stroke="{borde}" stroke-width="{grosor}"{d}/>')

    def texto(self, x, y, s, tam=15, peso=400, color=C_TXT, ancla="middle", cursiva=False):
        est = ' font-style="italic"' if cursiva else ""
        self.e.append(f'<text x="{x}" y="{y}" font-family="{FUENTE}" font-size="{tam}" font-weight="{peso}" fill="{color}" text-anchor="{ancla}"{est}>{escape(s)}</text>')

    def caja(self, x, y, w, h, titulo, lineas=(), ia=False, fondo=None, borde=None, tam_t=16.5, tam_l=14.5, guiones=None, num=None):
        self.rect(x, y, w, h, fondo or (C_IA_FONDO if ia else "#fff"), borde or (C_IA_BORDE if ia else C_BORDE),
                  2.2 if ia else 1.6, guiones=guiones)
        n = 1 + len(lineas)
        alto_txt = tam_t + (n - 1) * (tam_l + 4)
        y0 = y + (h - alto_txt) / 2 + tam_t - 3
        if num is not None:
            self.e.append(f'<circle cx="{x + 16}" cy="{y + 16}" r="11" fill="{C_IA_BORDE if ia else "#59626c"}"/>')
            self.texto(x + 16, y + 21, str(num), 13, 700, "#fff")
        self.texto(x + w / 2, y0, titulo, tam_t, 700)
        for i, l in enumerate(lineas):
            self.texto(x + w / 2, y0 + (i + 1) * (tam_l + 4), l, tam_l, 400, C_SEC)

    def flecha(self, puntos, guiones=None, color=C_FLECHA, grosor=1.8, punta=True):
        pts = " ".join(f"{a},{b}" for a, b in puntos)
        d = f' stroke-dasharray="{guiones}"' if guiones else ""
        m = ' marker-end="url(#punta)"' if punta else ""
        self.e.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{grosor}"{d}{m}/>')

    def svg(self):
        defs = ('<defs><marker id="punta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{C_FLECHA}"/></marker></defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<rect width="100%" height="100%" fill="#fff"/>{defs}' + "".join(self.e) + "</svg>")


def leyenda(c, x, y, extra=True):
    c.rect(x, y, 26, 16, C_IA_FONDO, C_IA_BORDE, 2, r=4); c.texto(x + 34, y + 13, "usa IA", 13.5, 400, C_SEC, "start")
    c.rect(x + 110, y, 26, 16, "#fff", C_BORDE, 1.6, r=4); c.texto(x + 144, y + 13, "regla o proceso convencional", 13.5, 400, C_SEC, "start")
    if extra:
        c.flecha([(x + 360, y + 8), (x + 400, y + 8)]); c.texto(x + 408, y + 13, "en línea", 13.5, 400, C_SEC, "start")
        c.flecha([(x + 475, y + 8), (x + 515, y + 8)], guiones="6 5"); c.texto(x + 523, y + 13, "fuera de línea o carga", 13.5, 400, C_SEC, "start")


# ------------------------------------------------------------------ Figura 1
def figura1():
    c = Lienzo(1000, 610)
    leyenda(c, 24, 14)
    # Carril A: base de conocimiento
    c.rect(12, 44, 976, 330, "#fafafa", C_BORDE, 1.4, r=14)
    c.texto(28, 70, "A. Base de conocimiento (notebook 01_preparacion_datos)", 16, 700, C_TXT, "start")
    w, h, y1, y2 = 215, 92, 88, 250
    xs = [28, 271, 514, 757]
    fila1 = [("Fuentes oficiales", ["Código de Trabajo y", "Ley 2412 (SCIJ)", "MTSS, CCSS e INS"]),
             ("Extracción", ["PDF con PyMuPDF", "HTML con BeautifulSoup"]),
             ("Limpieza", ["encabezados, pies y páginas", "guiones, Unicode y espacios"]),
             ("Segmentación", ["un fragmento por artículo", "título, capítulo, reformas"])]
    for (t, l), x in zip(fila1, xs):
        c.caja(x, y1, w, h, t, l)
    for a, b in zip(xs, xs[1:]):
        c.flecha([(a + w, y1 + h / 2), (b - 4, y1 + h / 2)])
    fila2 = [("Carga al Conocimiento", ["nodo AI Agent Orientador;", "Jelou lo consulta con search"]),
             ("Validación", ["saltos, duplicados, derogados", "tamaño < 2 MB, nombre ≤ 30"]),
             ("Archivos .md", ["agrupados por rango", "de artículos"]),
             ("Encabezado de contexto", ["norma · título · artículo ·", "vigente a 2026 (+ palabras", "coloquiales, opcional)"])]
    for (t, l), x in zip(fila2, xs):
        c.caja(x, y2, w, h, t, l, ia=(t == "Carga al Conocimiento"))
    c.flecha([(xs[3] + w / 2, y1 + h), (xs[3] + w / 2, y2 - 4)])
    for a, b in zip(xs[1:][::-1], xs[:-1][::-1]):
        c.flecha([(a, y2 + h / 2), (b + w + 4, y2 + h / 2)])
    # Carril B: datos propios
    c.rect(12, 392, 976, 206, "#fafafa", C_BORDE, 1.4, r=14)
    c.texto(28, 418, "B. Datos propios para entrenar y evaluar", 16, 700, C_TXT, "start")
    yb, hb = 434, 70
    cajas_b = [(28, "Encuesta y paráfrasis", ["revisadas a mano"]), (271, "intenciones.csv", ["5 intenciones, ~40 por clase"]),
               (514, "División 80/20", ["estratificada, por id_original", "semilla 42"]), (757, "Línea base", ["TF-IDF + regresión logística", "(notebook 02)"])]
    for x, t, l in cajas_b:
        c.caja(x, yb, w, hb if len(l) == 1 else hb + 6, t, l, ia=(t == "Línea base"))
    for a, b in zip([x for x, *_ in cajas_b], [x for x, *_ in cajas_b][1:]):
        c.flecha([(a + w, yb + 35), (b - 4, yb + 35)])
    yc = 520
    cajas_c = [(28, "Banco de preguntas", ["~100, cuota por integrante"]), (271, "Validación legal", ["norma y respuesta (Parte 2)"]),
               (514, "Desarrollo 30 · prueba 70", ["estratificado por intención"]), (757, "Evaluación", ["notebook 03 (métricas)"])]
    for x, t, l in cajas_c:
        c.caja(x, yc, w, 66, t, l)
    for a, b in zip([x for x, *_ in cajas_c], [x for x, *_ in cajas_c][1:]):
        c.flecha([(a + w, yc + 33), (b - 4, yc + 33)])
    return c


# ------------------------------------------------------------------ Figura 3
def figura3():
    c = Lienzo(1000, 520)
    leyenda(c, 24, 14, extra=False)
    w, h, g = 172, 128, 25
    xs = [20 + i * (w + g) for i in range(5)]
    y1, y2 = 70, 300
    etapas1 = [(1, "Ingesta", ["fuentes oficiales", "Colab · Parte 2"], False),
               (2, "Limpieza", ["texto normalizado", "Colab · Parte 2"], False),
               (3, "Segmentación", ["un fragmento", "por artículo · Parte 2"], False),
               (4, "Carga al", ["Conocimiento", "Jelou · Partes 2 y 5"], True),
               (5, "Configuración", ["agentes, Tool y línea", "base · Partes 3, 5 y 6"], True)]
    etapas2 = [(9, "Monitoreo", ["eventos y «no útil»", "Partes 5 y 6"], False),
               (8, "Publicación", ["versión en Jelou: Tester", "y WhatsApp · Parte 5"], False),
               (7, "Evaluación", ["set de prueba (70)", "y robustez · Parte 6"], True),
               (6, "Validación", ["set de desarrollo (30)", "ajuste · Partes 5 y 6"], True),
               (None, None, None, None)]
    for x, (n, t, l, ia) in zip(xs, etapas1):
        c.caja(x, y1, w, h, t, l, ia=ia, num=n)
    for a, b in zip(xs, xs[1:]):
        c.flecha([(a + w, y1 + h / 2), (b - 4, y1 + h / 2)])
    # fila 2 de derecha a izquierda (6 bajo 5)
    orden2 = [(xs[4], etapas2[3]), (xs[3], etapas2[2]), (xs[2], etapas2[1]), (xs[1], etapas2[0])]
    for x, (n, t, l, ia) in orden2:
        c.caja(x, y2, w, h, t, l, ia=ia, num=n)
    c.flecha([(xs[4] + w / 2, y1 + h), (xs[4] + w / 2, y2 - 4)])
    for (a, _), (b, _) in zip(orden2, orden2[1:]):
        c.flecha([(a, y2 + h / 2), (b + w + 4, y2 + h / 2)])
    # retorno de 9 a 1
    c.flecha([(xs[1], y2 + h / 2), (40, y2 + h / 2), (40, y1 + h + 4)], guiones="6 5")
    c.texto(128, y2 + h / 2 - 40, "mejora continua:", 13.5, 700, C_SEC)
    c.texto(128, y2 + h / 2 - 22, "vuelve a la ingesta", 13.5, 400, C_SEC)
    c.texto(128, y2 + h / 2 + 26, "o a la configuración", 13.5, 400, C_SEC)
    c.texto(500, 478, "En este enfoque, «entrenar» es configurar instrucciones y Conocimiento sobre modelos preentrenados,", 14, 400, C_SEC, cursiva=True)
    c.texto(500, 498, "más el entrenamiento real de la línea base supervisada (TF-IDF + regresión logística).", 14, 400, C_SEC, cursiva=True)
    return c


# ------------------------------------------------------------------ Figura 4
def figura4():
    c = Lienzo(1000, 1000)
    leyenda(c, 24, 14)
    c.flecha([(722, 22), (762, 22)], guiones="7 5", color=C_ROJO, punta=False)
    c.texto(770, 27, "frontera de confianza", 13.5, 400, C_ROJO, "start")
    L, C1, C2, C3, W, WL = 30, 280, 460, 640, 165, 220
    # persona usuaria y canal
    c.caja(L, 48, WL, 62, "Persona usuaria", ["joven que trabaja"])
    c.texto(L + WL + 16, 72, "escribe por el canal: Tester o WhatsApp de prueba (Jelou Apps);", 13.5, 400, C_SEC, "start")
    c.texto(L + WL + 16, 90, "en la entrega final, también desde la página web (GitHub Pages)", 13.5, 400, C_SEC, "start")
    c.flecha([(L + WL / 2, 110), (L + WL / 2, 186)])
    # panel en línea
    c.rect(12, 124, 810, 520, "none", C_BORDE, 1.4, r=14)
    c.texto(804, 148, "Skill BreteBot · Jelou Brain Studio (en línea)", 15.5, 700, C_TXT, "end")
    izq = [("Bienvenida y pregunta", ["aviso de IA y privacidad"], False),
           ("Enmascarar datos", ["nodo Código: cédula, DIMEX,", "teléfono y correo"], False),
           ("Clasificador", ["nodo AI Task: JSON con", "intención, confianza y caso"], True),
           ("Validar intención", ["nodo Código: revisa el JSON"], False),
           ("Enrutador", ["nodo Condicional: sensible", "→ confianza < 0,6 → ruta"], False)]
    ys = [190 + i * 90 for i in range(5)]
    for (t, l, ia), y in zip(izq, ys):
        c.caja(L, y, WL, 70, t, l, ia=ia, tam_l=13.5)
    for y in ys[:-1]:
        c.flecha([(L + WL / 2, y + 70), (L + WL / 2, y + 86)])
    yb = ys[4] + 35
    c.flecha([(L + WL, yb), (265, yb), (265, 168), (814, 168), (814, 376), (C3 + W + 4, 376)], punta=False)
    c.flecha([(814, 376), (C3 + W + 4, 376)])
    for x in (C1, C2, C3):
        c.flecha([(x + W / 2, 168), (x + W / 2, 186)])
    c.caja(C1, 190, W, 110, "Orientador", ["nodo AI Agent", "derecho y deber:", "cita o se abstiene", "Seguridad · DLP"], ia=True, tam_l=13.5)
    c.caja(C2, 190, W, 110, "Calculista", ["nodo AI Agent", "cálculo: pide datos", "y llama a la Tool", "Seguridad · DLP"], ia=True, tam_l=13.5)
    c.caja(C3, 190, W, 110, "Derivación", ["caso sensible:", "5 plantillas fijas", "MTSS 800-TRABAJO", "INS · PANI · 9-1-1"], tam_l=13.5)
    c.flecha([(C1 + W / 2, 300), (C1 + W / 2, 330)], guiones="4 4")
    c.texto(C1 + W / 2 + 8, 320, "search", 13, 400, C_SEC, "start")
    c.flecha([(C2 + W / 2, 300), (C2 + W / 2, 330)], guiones="4 4")
    c.texto(C2 + W / 2 + 8, 320, "llamada", 13, 400, C_SEC, "start")
    c.caja(C1, 334, W, 84, "Conocimiento", ["archivos .md", "por artículo"], ia=True, tam_l=13.5)
    c.caja(C2, 334, W, 84, "Tool Calculadora", ["JavaScript con", "parámetros 2026"], tam_l=13.5)
    c.caja(C3, 330, W, 92, "Fuera de dominio", ["mensaje fijo; si la", "confianza es baja,", "Lista aclaratoria"], tam_l=13.5)
    c.caja(C3, 440, W, 190, "Cierre y medición", ["Tool Finalizar: cierre", "o cambio de ruta", "(vuelve a Enmascarar)", "botones «Me sirvió»", "condiciones de", "evaluación y eventos", "de nodo"], tam_l=13.5)
    # frontera de confianza y proveedor
    c.flecha([(832, 116), (832, 652)], guiones="7 5", color=C_ROJO, punta=False)
    c.caja(848, 300, 140, 150, "Proveedor", ["del modelo (LLM)", "OpenAI o Google,", "según el modelo", "elegido"], ia=True, tam_l=13.5)
    c.flecha([(822, 430), (844, 430)])
    for i, t in enumerate(["solo recibe texto", "ya enmascarado y", "fragmentos del", "Conocimiento"]):
        c.texto(910, 480 + i * 17, t, 13, 700, C_ROJO)
    # panel fuera de línea
    c.rect(12, 676, 976, 312, "#f1f1ef", C_BORDE, 1.4, r=14)
    c.texto(28, 702, "Fuera de línea · Python en Colab, GitHub, Google Sheets y Drive", 15.5, 700, C_TXT, "start")
    c.caja(L, 720, WL, 84, "Notebook 01", ["limpieza y corte", "por artículo"], tam_l=13.5)
    c.caja(L, 884, WL, 84, "Fuentes oficiales", ["SCIJ, MTSS, CCSS, INS", "(PDF en Drive)"], tam_l=13.5)
    c.flecha([(L + WL / 2, 884), (L + WL / 2, 808)])
    c.caja(C1, 720, W, 84, "Archivos .md", ["< 1 MB cada uno,", "nombre ≤ 30"], tam_l=13.5)
    c.flecha([(L + WL, 762), (C1 - 4, 762)])
    c.flecha([(C1 + W / 2, 720), (C1 + W / 2, 422)], guiones="6 5")
    c.texto(C1 + W / 2 + 8, 560, "se cargan", 13, 700, C_SEC, "start")
    c.caja(C2, 720, W, 84, "calculadora.py", ["pytest: 55 pruebas;", "mismos casos en JS"], tam_l=13.5)
    c.flecha([(C2 + W / 2, 720), (C2 + W / 2, 422)], guiones="6 5")
    c.texto(C2 + W / 2 + 8, 560, "se porta a JS", 13, 700, C_SEC, "start")
    c.caja(C3, 720, W, 84, "Notebook 02", ["línea base TF-IDF +", "regresión logística"], ia=True, tam_l=13.5)
    c.caja(848, 720, 128, 84, "GitHub", ["código, prompts", "y diagramas"], tam_l=13.5)
    c.caja(C1, 884, W, 84, "Google Sheets", ["banco y hoja", "de resultados"], tam_l=13.5)
    c.caja(C2, 884, W, 84, "Notebook 03", ["métricas con", "IC de Wilson"], tam_l=13.5)
    c.flecha([(C1 + W, 926), (C2 - 4, 926)])
    c.caja(C3, 884, W, 84, "ruido.py", ["texto ruidoso y", "ataques de prueba"], tam_l=13.5)
    c.caja(848, 884, 128, 84, "Drive", ["PDF originales", "y capturas"], tam_l=13.5)
    return c



# ------------------------------------------------------------------ Figura 5
def figura5():
    c = Lienzo(1000, 1190)
    xs = {"U": 88, "S": 252, "K": 416, "A": 580, "B": 744, "M": 908}
    cab = {"U": ("Persona", "usuaria", False), "S": ("Skill: nodos", "de reglas", False), "K": ("Clasificador", "(AI Task)", True),
           "A": ("Ruta elegida", "(AI Agent o plantilla)", True), "B": ("Conocimiento", "o Tool", False), "M": ("Modelo", "(LLM)", True)}
    for k, x in xs.items():
        t1, t2, ia = cab[k]
        c.caja(x - 76, 12, 152, 58, t1, [t2], ia=ia, tam_t=15, tam_l=13)
        c.flecha([(x, 70), (x, 1176)], color="#c9ced6", grosor=1.4, punta=False)
    y = [100]

    def msg(a, b, texto, punteada=False, dy=40):
        yy = y[0]
        x1, x2 = xs[a], xs[b]
        c.flecha([(x1, yy), (x2 + (-6 if x2 > x1 else 6), yy)], guiones="6 4" if punteada else None, color="#4f5862")
        c.texto((x1 + x2) / 2, yy - 7, texto, 14, 400, C_TXT)
        y[0] += dy

    def nota(k, lineas, ancho=210, dy=None):
        yy = y[0] - 18
        h = 12 + 18 * len(lineas)
        c.rect(xs[k] - ancho / 2, yy, ancho, h, "#f4f4f2", C_BORDE, 1.2, r=6)
        for i, l in enumerate(lineas):
            c.texto(xs[k], yy + 20 + i * 18, l, 13.5, 400, C_TXT)
        y[0] += (dy or h + 16)

    def fragmento(etiqueta, y0, y1):
        c.rect(160, y0, 828, y1 - y0, "none", "#9aa1a9", 1.2, r=6, guiones="5 4")
        c.rect(160, y0, 140, 22, "#eef0f2", "#9aa1a9", 1.2, r=6)
        c.texto(230, y0 + 16, etiqueta, 13, 700, C_TXT)

    msg("U", "S", "1. consulta (Tester o WhatsApp)")
    nota("S", ["2. bienvenida y aviso;", "regex enmascara cédula,", "DIMEX, teléfono y correo"])
    msg("S", "K", "3. texto enmascarado")
    msg("K", "M", "4. instrucciones + texto")
    msg("M", "K", "5. JSON: intención, confianza, caso", punteada=True)
    msg("K", "S", "6. JSON guardado en $context", punteada=True)
    nota("S", ["7. validar y enrutar:", "sensible primero; si la", "confianza < 0,6, aclarar"])
    y0 = y[0] - 12; y[0] += 34
    msg("S", "A", "8a. Orientador")
    msg("A", "B", "search en el Conocimiento")
    msg("B", "A", "fragmentos por artículo", punteada=True)
    msg("A", "M", "pregunta + fragmentos (Seguridad, DLP)")
    msg("M", "A", "respuesta con «Fundamento:» o abstención", punteada=True, dy=34)
    fragmento("derecho o deber", y0, y[0] - 6)
    y0 = y[0]; y[0] += 46
    msg("S", "A", "8b. Calculista")
    msg("A", "U", "pide un dato faltante por mensaje")
    msg("U", "A", "salarios, fechas y motivo")
    msg("A", "B", "llama la Tool")
    msg("B", "A", "monto, desglose y artículo", punteada=True, dy=34)
    fragmento("cálculo", y0, y[0] - 6)
    y0 = y[0]; y[0] += 46
    msg("S", "A", "8c. plantilla fija (sin LLM)", dy=34)
    fragmento("caso sensible", y0, y[0] - 6)
    y[0] += 22
    msg("A", "U", "9. respuesta + botones «Me sirvió» / «No me sirvió»")
    msg("U", "A", "10. retroalimentación o «gracias»")
    nota("A", ["11. Tool Finalizar: cierre o cambio de", "ruta; se evalúan las condiciones", "y se registran los eventos"], ancho=300)
    return c

# ------------------------------------------------------------------ Figura 6
def figura6():
    c = Lienzo(1000, 560)
    leyenda(c, 24, 14, extra=False)
    w, h, g = 190, 100, 40
    xs = [20, 20 + w + g, 20 + 2 * (w + g)]
    y1, y2 = 90, 330
    arriba = [("Monitoreo", ["condiciones de evaluación,", "eventos, costo, «no útil»"], True),
              ("Revisión", ["respuestas «no útil»", "y abstenciones"], False),
              ("Clasificar el error", ["datos · recuperación ·", "instrucciones · cálculo ·", "enrutamiento"], False)]
    abajo = [("Publicar versión", ["vN+1 con registro", "de cambios"], False),
             ("Regresión", ["set de prueba + pytest;", "ninguna meta baja"], False),
             ("Corrección", ["la Parte dueña", "del componente"], False)]
    for x, (t, l, ia) in zip(xs, arriba):
        c.caja(x, y1, w, h, t, l, ia=ia, tam_l=13.5)
    for x, (t, l, ia) in zip(xs, abajo):
        c.caja(x, y2, w, h, t, l, ia=ia, tam_l=13.5)
    for a, b in zip(xs, xs[1:]):
        c.flecha([(a + w, y1 + h / 2), (b - 4, y1 + h / 2)])
        c.flecha([(b, y2 + h / 2), (a + w + 4, y2 + h / 2)])
    c.flecha([(xs[2] + w / 2, y1 + h), (xs[2] + w / 2, y2 - 4)])
    c.flecha([(xs[0] + w / 2, y2), (xs[0] + w / 2, y1 + h + 4)])
    c.texto(xs[1] + w / 2, (y1 + h + y2) / 2 - 4, "ciclo de mejora de BreteBot", 16, 700)
    c.texto(xs[1] + w / 2, (y1 + h + y2) / 2 + 18, "(cada versión queda en el historial de Jelou)", 13, 400, C_SEC)
    c.rect(706, 60, 278, 488, "#f1f1ef", C_BORDE, 1.4, r=14)
    c.texto(845, 90, "Disparadores calendarizados", 15.5, 700)
    filas = [("Salarios mínimos", "nuevo decreto cada año"), ("Feriados", "calendario anual del MTSS"),
             ("Reformas legales", "revisión mensual en SCIJ"), ("Modelo de lenguaje", "cambio de modelo en Jelou"),
             ("Piloto con jóvenes", "5 a 10 personas (final)")]
    for i, (a, b) in enumerate(filas):
        c.caja(722, 108 + i * 86, 246, 70, a, [b], tam_t=15, tam_l=13.5)
    c.flecha([(706, y2 + h / 2), (xs[2] + w + 4, y2 + h / 2)], guiones="6 5")
    c.texto(xs[2] + w, y2 + h + 26, "los disparadores actualizan datos o parámetros y abren una versión nueva", 13, 400, C_SEC, "end", cursiva=True)
    return c


def exportar(nombre, lienzo):
    svg = lienzo.svg()
    (AQUI / f"{nombre}.svg").write_text(svg, encoding="utf-8")
    return svg


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    figuras = {"figura01_pipeline_datos": figura1(), "figura03_flujo_general": figura3(),
               "figura04_arquitectura_ampliada": figura4(), "figura05_secuencia": figura5(), "figura06_ciclo_operacion": figura6()}
    with sync_playwright() as p:
        nav = p.chromium.launch()
        for nombre, lz in figuras.items():
            svg = exportar(nombre, lz)
            pag = nav.new_page(viewport={"width": lz.w, "height": lz.h}, device_scale_factor=2)
            pag.set_content(f"<html><body style='margin:0'>{svg}</body></html>")
            pag.wait_for_timeout(200)
            pag.screenshot(path=str(PNG / f"{nombre}.png"), clip={"x": 0, "y": 0, "width": lz.w, "height": lz.h})
            pag.close()
            print("ok", nombre)
        nav.close()
