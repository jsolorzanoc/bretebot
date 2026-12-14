"""Corre cada caso de casos_prueba.json en Python y en la Tool de JavaScript, y guarda la comparación.

Uso (desde calculadora/):  python exportar_resultados.py
Salida: resultados_pruebas.csv, con el monto esperado, el obtenido en Python, el obtenido en
JavaScript (Node.js) y si ambos coinciden con lo esperado. Es la fuente de la tabla de resultados
de la calculadora en el documento.
"""
import csv
import json
import subprocess
from pathlib import Path

from calculadora import calcular, cargar_parametros

AQUI = Path(__file__).parent
DATOS = json.loads((AQUI / "casos_prueba.json").read_text(encoding="utf-8"))
PARAMS = cargar_parametros()

JS = r"""
const { calcular } = require('./tool_jelou/calculadora_laboral.js');
const datos = JSON.parse(require('fs').readFileSync('casos_prueba.json', 'utf8'));
const out = {};
for (const c of [...datos.casos, ...datos.errores_esperados]) {
  try { const r = calcular({ tipo_calculo: c.tipo, ...c.entrada }); out[c.id] = { monto: r.monto, dias: r.dias }; }
  catch (e) { out[c.id] = { error: String(e.message || e) }; }
}
console.log(JSON.stringify(out));
"""


def python(caso):
    try:
        r = calcular(caso["tipo"], params=PARAMS, **caso["entrada"])
        return {"monto": r["monto"], "dias": r["dias"]}
    except ValueError as e:
        return {"error": str(e)}


def cerca(a, b):
    return a is not None and b is not None and abs(a - b) < 0.005


def main():
    js = json.loads(subprocess.run(["node", "-e", JS], cwd=AQUI, capture_output=True, text=True, check=True).stdout)
    filas = []
    for c in DATOS["casos"]:
        py, nd = python(c), js[c["id"]]
        esp = c["esperado"]
        ok = cerca(py.get("monto"), esp["monto"]) and cerca(nd.get("monto"), esp["monto"])
        if "dias" in esp:
            ok = ok and cerca(py.get("dias"), esp["dias"]) and cerca(nd.get("dias"), esp["dias"])
        filas.append({"id": c["id"], "tipo": c["tipo"], "descripcion": c["descripcion"],
                      "entrada": json.dumps(c["entrada"], ensure_ascii=False),
                      "esperado_monto": esp["monto"], "python_monto": py.get("monto", ""), "js_monto": nd.get("monto", ""),
                      "esperado_dias": esp.get("dias", ""), "python_dias": py.get("dias", "") if "dias" in esp else "",
                      "js_dias": nd.get("dias", "") if "dias" in esp else "", "resultado": "Pasa" if ok else "Falla"})
    for e in DATOS["errores_esperados"]:
        py, nd = python(e), js[e["id"]]
        ok = "error" in py and "error" in nd
        filas.append({"id": e["id"], "tipo": e["tipo"], "descripcion": e["descripcion"],
                      "entrada": json.dumps(e["entrada"], ensure_ascii=False),
                      "esperado_monto": "error", "python_monto": py.get("error", py.get("monto")),
                      "js_monto": nd.get("error", nd.get("monto")), "esperado_dias": "", "python_dias": "", "js_dias": "",
                      "resultado": "Pasa" if ok else "Falla"})
    with open(AQUI / "resultados_pruebas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    pasan = sum(f["resultado"] == "Pasa" for f in filas)
    print(f"{pasan} de {len(filas)} casos coinciden en Python y JavaScript -> resultados_pruebas.csv")


if __name__ == "__main__":
    main()
