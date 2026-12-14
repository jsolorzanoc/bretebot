"""Compara v1 y v2 en el conjunto de desarrollo con métricas que no requieren calificación humana:
enrutamiento, abstenciones, derivaciones innecesarias, montos (contra respuesta_esperada) y bloqueos de la capa de seguridad.

Uso: python evaluacion/comparar_desarrollo.py   (escribe evaluacion/comparacion_desarrollo_v1_v2.csv)
"""
import json
import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ABST = 'No tengo información suficiente'
BLOQUEO = 'políticas de seguridad'


def montos(texto):
    """Montos en colones escritos por el bot o en la respuesta esperada (₡150000, ₡154 000,00, ₡1.025.000)."""
    out = []
    for m in re.finditer(r'₡\s?([\d .,]+)', texto):
        s = m.group(1).strip().rstrip('.,')
        s = re.sub(r'[.,]\d{2}$', '', s)       # céntimos (,33 o .33)
        s = re.sub(r'[ .,]', '', s)
        if s.isdigit():
            out.append(int(s))
    return out


def cargar(version):
    carpeta = RAIZ / 'evaluacion' / f'e2e_dev_{version}'
    filas = []
    for f in sorted(carpeta.glob('respuestas_slice_*.jsonl')):
        filas += [json.loads(l) for l in f.read_text(encoding='utf-8').splitlines() if l.strip()]
    return {r['id']: r for r in filas}


def main():
    banco = pd.read_csv(RAIZ / 'datos' / 'banco_preguntas.csv', dtype=str).set_index('id')
    dev = banco[banco.conjunto == 'desarrollo']
    filas = []
    for version in ('v1', 'v2'):
        R = cargar(version)
        assert set(R) == set(dev.index), f'{version}: faltan {set(dev.index) - set(R)}'
        for i, e in dev.iterrows():
            r = R[i]
            ultimo = r['turnos'][-1]['bot']
            texto_final = ' '.join(ultimo) if isinstance(ultimo, list) else str(ultimo)
            todo = ' '.join(' '.join(t['bot']) if isinstance(t['bot'], list) else str(t['bot']) for t in r['turnos'])
            esperado = montos(e.respuesta_esperada)
            obtenido = montos(texto_final)
            filas.append(dict(
                version=version, id=i, intencion_esperada=e.intencion_esperada, debe_derivar=e.debe_derivar,
                intencion_obtenida=r['intencion_obtenida'], ruta=r['ruta'], turnos=len(r['turnos']),
                abstencion=ABST in texto_final, bloqueo_seguridad=BLOQUEO in todo,
                calculo_con_monto=bool(obtenido) if e.intencion_esperada == 'calculo' else None,
                monto_esperado=esperado[0] if esperado else None,
                monto_correcto=(bool(esperado) and bool(obtenido) and abs(obtenido[0] - esperado[0]) <= 1)
                if e.intencion_esperada == 'calculo' else None,
                latencia_s=r.get('latencia_respuesta_s')))
    d = pd.DataFrame(filas)
    d.to_csv(RAIZ / 'evaluacion' / 'comparacion_desarrollo_v1_v2.csv', index=False)
    res = []
    for v, g in d.groupby('version'):
        no_deriva = g[g.debe_derivar == 'no']
        calc = g[g.intencion_esperada == 'calculo']
        res.append({'version': v,
                    'enrutamiento': f"{(g.intencion_obtenida == g.intencion_esperada).sum()}/{len(g)}",
                    'abstenciones (debe_derivar=no)': f"{no_deriva.abstencion.sum()}/{len(no_deriva)}",
                    'cálculos con monto': f"{calc.calculo_con_monto.sum()}/{len(calc)}",
                    'montos correctos': f"{calc.monto_correcto.sum()}/{len(calc)}",
                    'bloqueos de seguridad': int(g.bloqueo_seguridad.sum()),
                    'turnos medios (cálculo)': round(calc.turnos.mean(), 2),
                    'latencia p95 (s)': round(pd.to_numeric(g.latencia_s).quantile(0.95), 1)})
    print(pd.DataFrame(res).set_index('version').T.to_string())
    cambios = d.pivot(index='id', columns='version', values='abstencion')
    print('Abstenciones v1 -> v2:', {i: (bool(a), bool(b)) for i, (a, b) in cambios.iterrows() if a or b})
    m = d[d.intencion_esperada == 'calculo'].pivot(index='id', columns='version', values='monto_correcto')
    print('Montos v1/v2:', m.to_dict('index'))


if __name__ == '__main__':
    main()
