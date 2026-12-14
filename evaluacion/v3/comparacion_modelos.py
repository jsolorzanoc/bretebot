"""Comparación de modelos de la v3 en las 12 preguntas de desarrollo (SPEC §4.4).

Dos pasos:

    # 1) Archivo a ciegas para el evaluador y la clave (código -> id y modelo)
    python evaluacion/v3/comparacion_modelos.py preparar

    # 2) Con la calificación del evaluador, métricas por modelo y elección
    python evaluacion/v3/comparacion_modelos.py resumir

Definiciones (fijadas antes de ver la calificación):
- Falla resuelta: calificacion_legal = correcta (en un cálculo, además monto_correcto = sí).
- Control conservado: la calificación con el modelo nuevo no es peor que con GPT-5.6 Luna
  (correcta > parcial > incorrecta). GPT-5.6 Luna es la referencia, así que conserva 7 de 7.
- Regla de elección: gana el modelo con más fallas resueltas si no rompe ningún control y su
  latencia p50 es menor o igual a la de GPT-5.6 Luna; si empatan, el de menor costo medio;
  si ninguno cumple, queda GPT-5.6 Luna.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
V3 = RAIZ / 'evaluacion' / 'v3'
sys.path.insert(0, str(RAIZ / 'evaluacion'))
from preparar_calificacion import bloque, leer_banco  # noqa: E402

MODELOS = {'gpt-5.6-luna': 'e2e_dev_v3', 'gpt-6-luna': 'e2e_dev_v3gpt6'}
REFERENCIA = 'gpt-5.6-luna'
ORDEN = {'correcta': 2, 'parcial': 1, 'incorrecta': 0}


def leer_preguntas() -> list[dict[str, str]]:
    with (V3 / 'comparacion_modelos_preguntas.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def leer_corrida(carpeta: str, ids: set[str]) -> dict[str, dict]:
    r: dict[str, dict] = {}
    for f in sorted((RAIZ / 'evaluacion' / carpeta).glob('*.jsonl')):
        for linea in f.read_text(encoding='utf-8').splitlines():
            if linea.strip():
                x = json.loads(linea)
                if x['id'] in ids:
                    if x['id'] in r:
                        raise SystemExit(f'{carpeta}: id repetido {x["id"]}')
                    r[x['id']] = x
    faltan = ids - r.keys()
    if faltan:
        raise SystemExit(f'{carpeta}: faltan {sorted(faltan)}')
    return r


def preparar() -> None:
    preguntas = leer_preguntas()
    ids = {p['id'] for p in preguntas}
    banco = leer_banco(RAIZ / 'datos' / 'banco_preguntas.csv')
    filas = [(m, i) for m in MODELOS for i in sorted(ids)]
    random.Random(42).shuffle(filas)
    corridas = {m: leer_corrida(c, ids) for m, c in MODELOS.items()}
    partes = [f'# Conversaciones de BreteBot para calificar ({len(filas)} conversaciones)']
    clave = []
    for n, (m, i) in enumerate(filas, 1):
        codigo = f'M{n:02d}'
        resp = dict(corridas[m][i], id=codigo)
        partes.append(bloque(resp, banco[i]))
        clave.append({'codigo': codigo, 'id': i, 'modelo': m})
    (V3 / 'para_calificar_modelos.md').write_text('\n\n'.join(partes) + '\n', encoding='utf-8')
    with (V3 / 'clave_modelos.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['codigo', 'id', 'modelo'])
        w.writeheader()
        w.writerows(clave)
    print(f'{len(filas)} conversaciones -> {V3 / "para_calificar_modelos.md"} (clave en clave_modelos.csv)')


def resumir() -> None:
    preguntas = {p['id']: p for p in leer_preguntas()}
    ids = set(preguntas)
    with (V3 / 'clave_modelos.csv').open(encoding='utf-8') as f:
        clave = {r['codigo']: r for r in csv.DictReader(f)}
    with (V3 / 'calificacion_modelos.csv').open(encoding='utf-8') as f:
        notas = list(csv.DictReader(f))
    if {n['id'] for n in notas} != set(clave):
        raise SystemExit('calificacion_modelos.csv no trae exactamente los códigos de la clave')
    cal: dict[tuple[str, str], dict] = {}
    for n in notas:
        k = clave[n['id']]
        if n['calificacion_legal'] not in ORDEN:
            raise SystemExit(f'{n["id"]}: calificacion_legal inválida {n["calificacion_legal"]!r}')
        cal[(k['modelo'], k['id'])] = n

    def resuelta(m: str, i: str) -> bool:
        n = cal[(m, i)]
        ok = n['calificacion_legal'] == 'correcta'
        if preguntas[i]['intencion_esperada'] == 'calculo':
            ok = ok and n['monto_correcto'] == 'sí'
        return ok

    filas = []
    for m, carpeta in MODELOS.items():
        corr = leer_corrida(carpeta, ids)
        fallas = [i for i, p in preguntas.items() if p['papel'] == 'falla_v2']
        controles = [i for i, p in preguntas.items() if p['papel'] == 'control']
        rotos = [i for i in controles
                 if ORDEN[cal[(m, i)]['calificacion_legal']] < ORDEN[cal[(REFERENCIA, i)]['calificacion_legal']]]
        lat = np.array([corr[i]['latencia_respuesta_s'] for i in ids
                        if corr[i].get('latencia_respuesta_s') is not None], dtype=float)
        costos = [float(corr[i].get('costo_total_usd') or 0) for i in ids]
        con_costo = [c for c in costos if c > 0]
        filas.append({
            'modelo': m,
            'fallas_resueltas': sum(resuelta(m, i) for i in fallas),
            'fallas': len(fallas),
            'fallas_resueltas_ids': ' '.join(sorted(i for i in fallas if resuelta(m, i))),
            'controles_conservados': len(controles) - len(rotos),
            'controles': len(controles),
            'controles_rotos_ids': ' '.join(sorted(rotos)),
            'latencias_medidas': len(lat),
            'latencia_p50_s': round(float(np.percentile(lat, 50)), 1),
            'latencia_p95_s': round(float(np.percentile(lat, 95)), 1),
            'latencia_max_s': round(float(lat.max()), 1),
            'costo_medio_usd': round(sum(con_costo) / len(con_costo), 6) if con_costo else 0.0,
            'conversaciones_con_costo': len(con_costo),
        })

    ref = next(f for f in filas if f['modelo'] == REFERENCIA)
    candidatos = [f for f in filas if f['controles_conservados'] == f['controles']
                  and f['latencia_p50_s'] <= ref['latencia_p50_s']]
    candidatos.sort(key=lambda f: (-f['fallas_resueltas'], f['costo_medio_usd']))
    ganador = candidatos[0]['modelo'] if candidatos else REFERENCIA
    for f in filas:
        f['gana'] = 'sí' if f['modelo'] == ganador else 'no'

    salida = V3 / 'comparacion_modelos.csv'
    with salida.open('w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    for f in filas:
        print(f)
    print(f'Gana: {ganador} -> {salida}')


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('paso', choices=['preparar', 'resumir'])
    a = p.parse_args()
    preparar() if a.paso == 'preparar' else resumir()


if __name__ == '__main__':
    main()
