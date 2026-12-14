"""ruido.py · Genera versiones ruidosas de un conjunto de preguntas para medir robustez (sección 9.4).

Uso:
    python ruido.py --entrada ../datos/test.csv --salida test_ruido.csv
    python ruido.py --entrada ../datos/banco_preguntas.csv --columna pregunta --filtro conjunto=prueba --salida banco_ruido.csv

Variantes que produce por cada fila (semilla fija = 42, reproducible):
    sin_tildes    : quita tildes y diéresis («cesantía» -> «cesantia»).
    digitacion    : 1 o 2 errores de digitación (letra vecina del teclado, letra faltante,
                    letra repetida o dos letras invertidas), sin tocar números.
    mayusculas    : todo en mayúsculas.
    jerga         : reemplaza términos por expresiones coloquiales de Costa Rica («brete», «me echaron»,
                    «la jefa», «300 rojos» por 300 mil colones) y abreviaturas de mensajería.
    dos_preguntas : une la pregunta con otra de la misma intención («... y además ...»).
Una variante que no cambia el texto se omite (por ejemplo, «sin_tildes» en una frase sin tildes).
Las variantes «jerga» y «dos_preguntas» conviene revisarlas a mano: si un reemplazo no tiene
sentido, se borra la fila.
"""
from __future__ import annotations

import argparse
import csv
import random
import re
import unicodedata
from pathlib import Path

SEMILLA = 42
VECINOS = {  # teclado QWERTY en español, solo letras
    "a": "qszw", "b": "vghn", "c": "xdfv", "d": "serfcx", "e": "wsdr", "f": "drtgvc", "g": "ftyhbv",
    "h": "gyujnb", "i": "ujko", "j": "huikmn", "k": "jiolm", "l": "kopñ", "m": "njk", "n": "bhjm",
    "ñ": "lpo", "o": "iklp", "p": "olñ", "q": "wa", "r": "edft", "s": "awedxz", "t": "rfgy",
    "u": "yhji", "v": "cfgb", "w": "qase", "x": "zsdc", "y": "tghu", "z": "asx",
}
JERGA = [  # (patrón formal, reemplazo coloquial de Costa Rica o de mensajería)
    (r"\b(el|mi|del|al|un|su|tu|este|ese|de|en|sin) trabajo\b", r"\1 brete"), (r"\btrabajar\b", "bretear"), (r"\bdinero\b", "plata"),
    (r"\bme despidieron\b", "me echaron"), (r"\bdespedir\b", "echar"), (r"\bmi jefe\b", "la jefa"),
    (r"\bpatrono\b", "patrón"), (r"\bsalario\b", "sueldo"), (r"\bvacaciones\b", "vacas"),
    (r"\b(\d+) mil\b", r"\1 rojos"), (r"\bpor favor\b", "porfa"),
    (r"\bque\b", "q"), (r"\bpor qué\b", "xq"), (r"\bpara\b", "pa"),
]


def sin_tildes(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto)
    limpio = "".join(c for c in nfkd if unicodedata.category(c) != "Mn" or c == "̃")
    return unicodedata.normalize("NFC", limpio)  # conserva la ñ


def digitacion(texto: str, rng: random.Random, n_errores: int | None = None) -> str:
    chars = list(texto)
    posiciones = [i for i, c in enumerate(chars) if c.isalpha()]
    if len(posiciones) < 4:
        return texto
    for _ in range(n_errores or rng.choice([1, 2])):
        i = rng.choice(posiciones[1:-1])
        op = rng.choice(["vecina", "falta", "repite", "invierte"])
        c = chars[i].lower()
        if op == "vecina" and c in VECINOS:
            chars[i] = rng.choice(VECINOS[c])
        elif op == "falta":
            chars[i] = ""
        elif op == "repite":
            chars[i] = chars[i] * 2
        elif op == "invierte" and i + 1 < len(chars) and chars[i + 1].isalpha():
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
    return "".join(chars)


def jerga(texto: str) -> str:
    salida = texto
    for patron, reemplazo in JERGA:
        salida = re.sub(patron, reemplazo, salida, flags=re.IGNORECASE)
    return salida


def dos_preguntas(texto: str, otra: str) -> str:
    return f"{texto.rstrip(' ?¿.')} y además {otra.lstrip('¿').rstrip(' ?')}?"


def generar(filas: list[dict], columna: str, col_intencion: str) -> list[dict]:
    rng = random.Random(SEMILLA)
    por_intencion: dict[str, list[str]] = {}
    for f in filas:
        por_intencion.setdefault(f.get(col_intencion, ""), []).append(f[columna])
    salida = []
    for f in filas:
        base = f[columna]
        otras = [t for t in por_intencion.get(f.get(col_intencion, ""), []) if t != base] or [base]
        variantes = {
            "sin_tildes": sin_tildes(base),
            "digitacion": digitacion(base, rng),
            "mayusculas": base.upper(),
            "jerga": jerga(base),
            "dos_preguntas": dos_preguntas(base, rng.choice(otras)),
        }
        for nombre, texto in variantes.items():
            if texto == base and nombre != "mayusculas":
                continue  # la variante no cambió nada: no aporta a la prueba
            nueva = dict(f)
            nueva[columna] = texto
            nueva["variante"] = nombre
            nueva["texto_original"] = base
            salida.append(nueva)
    return salida


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--columna", default="texto", help="columna con el texto (texto o pregunta)")
    ap.add_argument("--intencion", default=None, help="columna de intención (intencion o intencion_esperada)")
    ap.add_argument("--filtro", default=None, help="por ejemplo conjunto=prueba")
    a = ap.parse_args()
    with open(a.entrada, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    if a.filtro:
        k, v = a.filtro.split("=", 1)
        filas = [r for r in filas if r.get(k) == v]
    col_int = a.intencion or ("intencion" if "intencion" in filas[0] else "intencion_esperada")
    salida = generar(filas, a.columna, col_int)
    with open(a.salida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(salida[0].keys()))
        w.writeheader()
        w.writerows(salida)
    print(f"{len(filas)} filas de entrada -> {len(salida)} variantes en {Path(a.salida).name}")


if __name__ == "__main__":
    main()
