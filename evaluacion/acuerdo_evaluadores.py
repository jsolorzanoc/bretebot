"""Acuerdo entre los dos evaluadores (A y B) con el kappa de Cohen.

Para cada campo de la rúbrica se usan las filas en las que al menos un evaluador lo
marcó; una celda vacía cuenta como la categoría «vacío». Escribe el resumen en CSV y
lista las preguntas en desacuerdo, que después se resuelven a mano en
calificacion_final.csv.

Uso:
    python evaluacion/acuerdo_evaluadores.py --carpeta evaluacion/e2e_v2
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

CAMPOS = ["cita_correcta", "cita_valida", "calificacion_legal", "derivo", "monto_correcto"]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--carpeta", type=Path, required=True)
    a = p.parse_args()

    ca = pd.read_csv(a.carpeta / "calificacion_A.csv", dtype=str).fillna("")
    cb = pd.read_csv(a.carpeta / "calificacion_B.csv", dtype=str).fillna("")
    if sorted(ca.id) != sorted(cb.id):
        raise SystemExit("Los dos archivos no tienen las mismas preguntas")
    df = ca.merge(cb, on="id", suffixes=("_A", "_B"))

    filas = []
    for campo in CAMPOS:
        x, y = df[f"{campo}_A"].str.strip().str.lower(), df[f"{campo}_B"].str.strip().str.lower()
        usar = (x != "") | (y != "")
        x, y = x[usar], y[usar]
        acuerdo = (x == y).mean()
        kappa = cohen_kappa_score(x, y) if len(set(x) | set(y)) > 1 else 1.0
        desacuerdos = " ".join(df.loc[x.index[x != y], "id"])
        filas.append(dict(campo=campo, n=int(usar.sum()), acuerdo=round(acuerdo, 3), kappa_cohen=round(kappa, 3), desacuerdos=desacuerdos))

    salida = pd.DataFrame(filas)
    salida.to_csv(a.carpeta / "acuerdo_evaluadores.csv", index=False)
    print(salida.to_string(index=False))


if __name__ == "__main__":
    main()
