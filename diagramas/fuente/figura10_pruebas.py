"""Figura 10: captura de la ejecución real de pytest y de la prueba de paridad en Node.js.
Lee las salidas guardadas en calculadora/evidencia_*.txt (no edita su contenido) y las dibuja como terminal.
"""
from html import escape
from pathlib import Path
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).parent
CALC = AQUI.parent.parent / "calculadora"
pytest_txt = (CALC / "evidencia_pytest.txt").read_text(encoding="utf-8").rstrip("\n").splitlines()
paridad_txt = (CALC / "evidencia_paridad_js.txt").read_text(encoding="utf-8").rstrip("\n").splitlines()


def colorear(linea):
    l = escape(linea)
    l = l.replace("PASSED", '<span style="color:#1a7f37;font-weight:700">PASSED</span>')
    l = l.replace("PASA ", '<span style="color:#1a7f37;font-weight:700">PASA </span>')
    if "passed in" in linea or linea.startswith("Resultado:"):
        l = f'<span style="color:#1a7f37;font-weight:700">{l}</span>'
    return l


# Encabezado, pruebas en dos columnas (para que la letra sea legible en el documento) y resumen.
# El texto es el de la ejecución guardada; solo cambia la disposición en la página.
pruebas = [x for x in pytest_txt if "::" in x]
casos = [x for x in pruebas if "::test_caso[" in x or "::test_errores[" in x]
auxiliares = [x for x in pruebas if x not in casos]
inicio = pytest_txt.index(pruebas[0])
encabezado = [x for x in pytest_txt[:inicio] if x.strip()]
cierre = [x for x in pytest_txt[pytest_txt.index(pruebas[-1]) + 1:] if x.strip()]
mitad = (len(casos) + 1) // 2
col1, col2 = casos[:mitad], casos[mitad:]

def bloque(lineas):
    return "<br>".join(colorear(x) for x in lineas)

gris = 'style="color:#57606a"'
html = f"""<html><body style="margin:0;background:#fff">
<div id="t" style="display:inline-block;margin:0;padding:16px 20px;background:#f6f8fa;border:1px solid #d0d7de;border-radius:8px;
font-family:'DejaVu Sans Mono',Consolas,monospace;font-size:13px;line-height:1.36;color:#1f2328;white-space:pre"><span {gris}>$ COLUMNS=60 python -m pytest -v test_calculadora.py</span><br>{bloque(encabezado)}<br><br>\
<div style="display:flex;gap:28px"><div>{bloque(col1)}</div><div>{bloque(col2)}</div></div>\
{bloque(auxiliares)}<br><br>{bloque(cierre)}<br><br>\
<span {gris}>$ node tool_jelou/test_paridad.js   # mismos casos en JavaScript (resumen)</span><br>{bloque(paridad_txt[-1:])}</div>
</body></html>"""

with sync_playwright() as p:
    nav = p.chromium.launch()
    pag = nav.new_page(viewport={"width": 1700, "height": 1200}, device_scale_factor=2)
    pag.set_content(html)
    pag.locator("#t").screenshot(path=str(AQUI.parent / "png" / "figura10_ejecucion_pruebas.png"))
    nav.close()
print("ok figura10")
