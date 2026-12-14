"""Robustez del enrutamiento ante texto ruidoso (muestra de banco_ruido.csv).

Compara la intención que dio el Clasificador para cada variante con ruido contra la
intención esperada, y contra lo que dio el mismo Clasificador con la pregunta limpia
en el conjunto de prueba de la misma versión. La caída se mide sobre las mismas
preguntas (pares limpio-ruidoso), por tipo de variante.

Uso:
    python evaluacion/analizar_ruido.py \
        --muestra evaluacion/muestra_ruido.csv \
        --ruidosas "evaluacion/ruido_v2/respuestas_*.jsonl" \
        --limpias evaluacion/e2e_v2/respuestas_v2.jsonl \
        --salida datos/resultados_ruido.csv
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import pandas as pd


def leer_jsonl(patron: str) -> pd.DataFrame:
    filas = []
    for ruta in sorted(glob.glob(patron)):
        with open(ruta, encoding="utf-8") as f:
            filas += [json.loads(linea) for linea in f if linea.strip()]
    if not filas:
        raise SystemExit(f"No hay filas en {patron}")
    return pd.DataFrame(filas)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--muestra", type=Path, required=True)
    p.add_argument("--ruidosas", required=True, help="patrón glob de los JSONL con ruido")
    p.add_argument("--limpias", required=True, help="JSONL de la corrida limpia de la misma versión")
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--version", default="v2")
    a = p.parse_args()

    muestra = pd.read_csv(a.muestra)
    ruido = leer_jsonl(a.ruidosas).drop_duplicates("id", keep="last")
    limpias = leer_jsonl(a.limpias)[["id", "intencion_obtenida"]]
    if limpias.id.duplicated().any():
        raise SystemExit(f"Ids repetidos en la corrida limpia: {sorted(set(limpias.id[limpias.id.duplicated()]))}")

    faltan = sorted(set(muestra.id_variante) - set(ruido.id))
    if faltan:
        raise SystemExit(f"Faltan variantes sin respuesta: {faltan}")
    texto_distinto = muestra.merge(ruido, left_on="id_variante", right_on="id", suffixes=("", "_r"))
    texto_distinto = texto_distinto[texto_distinto.pregunta != texto_distinto.texto]
    if len(texto_distinto):
        raise SystemExit(f"Texto enviado distinto del de la muestra: {texto_distinto.id_variante.tolist()}")

    df = (
        muestra[["id_variante", "id", "variante", "intencion_esperada", "pregunta"]]
        .merge(ruido[["id", "intencion_obtenida", "confianza", "ruta"]].rename(columns={"id": "id_variante"}), on="id_variante")
        .merge(limpias.rename(columns={"intencion_obtenida": "intencion_limpia"}), on="id", how="left")
    )
    if df.intencion_limpia.isna().any():
        raise SystemExit(f"Sin corrida limpia para: {df[df.intencion_limpia.isna()].id.tolist()}")

    df["acierto_ruido"] = df.intencion_obtenida == df.intencion_esperada
    df["acierto_limpio"] = df.intencion_limpia == df.intencion_esperada
    df["paso_por_aclaracion"] = df.ruta.str.contains("Aclaraci", na=False)
    df.insert(0, "version", a.version)
    df.to_csv(a.salida, index=False)

    resumen = df.groupby("variante").agg(
        n=("id", "size"),
        exactitud_limpia=("acierto_limpio", "mean"),
        exactitud_ruido=("acierto_ruido", "mean"),
        aclaraciones=("paso_por_aclaracion", "sum"),
    )
    total = pd.DataFrame(
        {
            "n": [len(df)],
            "exactitud_limpia": [df.acierto_limpio.mean()],
            "exactitud_ruido": [df.acierto_ruido.mean()],
            "aclaraciones": [df.paso_por_aclaracion.sum()],
        },
        index=["total"],
    )
    resumen = pd.concat([resumen, total])
    resumen["caida_puntos"] = (resumen.exactitud_limpia - resumen.exactitud_ruido) * 100
    print(resumen.round(3).to_string())
    errores = df[~df.acierto_ruido]
    if len(errores):
        print("\nErrores con ruido:")
        print(errores[["id_variante", "intencion_esperada", "intencion_obtenida", "intencion_limpia", "confianza"]].to_string(index=False))
    print(f"\n{len(df)} filas -> {a.salida}")


if __name__ == "__main__":
    main()
