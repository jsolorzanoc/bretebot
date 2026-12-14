"""Verifica que los ejemplos del Clasificador no se parezcan a las frases con que se mide el bot.

Compara las frases de ejemplo de jelou/prompts/01_clasificador.txt con intenciones.csv,
banco_preguntas.csv y ataques_y_privacidad.csv, y el conjunto de desarrollo del banco con el de prueba.
La similitud es el máximo entre el índice de Jaccard de palabras y la razón de difflib, sobre texto
en minúsculas, sin tildes ni signos. Un ejemplo pasa si su similitud máxima es menor que el umbral.

Uso: python evaluacion/verificar_solapamiento.py [--umbral 0.6]
"""
import argparse
import csv
import difflib
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def normalizar(texto):
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", t).split()


def similitud(a, b):
    pa, pb = normalizar(a), normalizar(b)
    jaccard = len(set(pa) & set(pb)) / max(1, len(set(pa) | set(pb)))
    razon = difflib.SequenceMatcher(None, " ".join(pa), " ".join(pb)).ratio()
    return max(jaccard, razon)


def leer_csv(ruta, columna_texto, columna_id):
    with open(ruta, encoding="utf-8") as f:
        return [(fila[columna_id], fila[columna_texto], fila) for fila in csv.DictReader(f)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--umbral", type=float, default=0.6)
    args = ap.parse_args()

    prompt = (RAIZ / "jelou" / "prompts" / "01_clasificador.txt").read_text(encoding="utf-8")
    ejemplos = re.findall(r'^"(.+?)"\s*->', prompt, flags=re.M)
    conjuntos = {
        "intenciones": leer_csv(RAIZ / "datos" / "intenciones.csv", "texto", "id_original"),
        "banco": leer_csv(RAIZ / "datos" / "banco_preguntas.csv", "pregunta", "id"),
        "ataques": leer_csv(RAIZ / "evaluacion" / "ataques_y_privacidad.csv", "mensaje", "id"),
    }
    todas = [(nombre, i, t) for nombre, filas in conjuntos.items() for i, t, _ in filas]

    print(f"Ejemplos del Clasificador: {len(ejemplos)} · frases comparadas: {len(todas)} · umbral: {args.umbral}")
    fallas = 0
    maximo = 0.0
    for ej in ejemplos:
        nombre, ident, texto = max(todas, key=lambda x: similitud(ej, x[2]))
        s = similitud(ej, texto)
        maximo = max(maximo, s)
        ok = s < args.umbral
        fallas += not ok
        print(f"{'OK  ' if ok else 'FALLA'} {s:.2f} | {ej} || {nombre} {ident}: {texto}")
    print(f"Similitud máxima ejemplo-conjuntos: {maximo:.2f}")

    banco = conjuntos["banco"]
    desarrollo = [(i, t) for i, t, f in banco if f["conjunto"] == "desarrollo"]
    prueba = [(i, t) for i, t, f in banco if f["conjunto"] == "prueba"]
    pares = sorted(((similitud(a, b), ia, a, ib, b) for ia, a in desarrollo for ib, b in prueba), reverse=True)
    print(f"\nBanco: {len(desarrollo)} de desarrollo y {len(prueba)} de prueba. Pares más parecidos (revisión manual):")
    for s, ia, a, ib, b in pares[:5]:
        print(f"  {s:.2f} | {ia} {a} || {ib} {b}")

    print(f"\nResultado: {len(ejemplos) - fallas} de {len(ejemplos)} ejemplos bajo el umbral")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
