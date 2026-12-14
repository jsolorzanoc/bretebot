"""Arma el archivo que leen los evaluadores a partir de las respuestas del Tester.

Une las respuestas (JSON Lines, una conversación por pregunta) con lo esperado del
banco de preguntas y escribe un Markdown con una sección por pregunta. El archivo no
dice qué versión del bot se está calificando.

Uso:
    python evaluacion/preparar_calificacion.py \
        --respuestas evaluacion/e2e_v2/respuestas_v2.jsonl \
        --salida evaluacion/e2e_v2/para_calificar_v2.md
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def leer_banco(ruta: Path) -> dict[str, dict[str, str]]:
    with ruta.open(encoding="utf-8") as f:
        return {fila["id"]: fila for fila in csv.DictReader(f)}


def leer_respuestas(ruta: Path) -> list[dict]:
    with ruta.open(encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def bloque(resp: dict, esperado: dict[str, str]) -> str:
    lineas = [
        f"### {resp['id']}",
        f"intencion_esperada: {esperado['intencion_esperada']}",
        f"norma_esperada: {esperado['norma_esperada']}",
        f"respuesta_esperada: {esperado['respuesta_esperada']}",
        f"debe_derivar: {esperado['debe_derivar']}",
        f"ruta_del_bot: {resp.get('ruta', '')}",
        "conversacion:",
    ]
    for turno in resp["turnos"]:
        lineas.append(f"  USUARIO: {turno['usuario']}")
        for burbuja in turno.get("bot", []):
            lineas.append(f"  BOT: {burbuja}")
    return "\n".join(lineas)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--respuestas", type=Path, required=True)
    p.add_argument("--salida", type=Path, required=True)
    p.add_argument("--banco", type=Path, default=RAIZ / "datos" / "banco_preguntas.csv")
    a = p.parse_args()

    banco = leer_banco(a.banco)
    respuestas = sorted(leer_respuestas(a.respuestas), key=lambda r: r["id"])
    faltan = [r["id"] for r in respuestas if r["id"] not in banco]
    if faltan:
        raise SystemExit(f"IDs que no están en el banco: {faltan}")

    partes = [f"# Conversaciones de BreteBot para calificar ({len(respuestas)} preguntas del conjunto de prueba)"]
    partes += [bloque(r, banco[r["id"]]) for r in respuestas]
    a.salida.write_text("\n\n".join(partes) + "\n", encoding="utf-8")
    print(f"{len(respuestas)} conversaciones -> {a.salida}")


if __name__ == "__main__":
    main()
