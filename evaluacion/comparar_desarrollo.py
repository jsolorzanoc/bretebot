"""Compara versiones del bot en el conjunto de desarrollo con métricas que no requieren calificación humana:
enrutamiento, abstenciones, derivaciones innecesarias, montos (contra respuesta_esperada) y bloqueos de la capa de seguridad.

Uso: python evaluacion/comparar_desarrollo.py [--versiones v2 v3] [--ids lista.csv] [--salida ruta.csv]
Lee las respuestas de evaluacion/e2e_dev_<versión>/respuestas_slice_*.jsonl; cada corrida va en su propia carpeta
(por ejemplo e2e_dev_v3 y e2e_dev_v3it2). Sin --ids, cada versión debe traer exactamente las preguntas de desarrollo del
banco; con --ids (un CSV con columna id), al menos esas, y solo esas se comparan. Sin argumentos compara v1 y v2 y escribe
evaluacion/comparacion_desarrollo_v1_v2.csv; con otras versiones, comparacion_desarrollo_<versiones unidas por _>.csv,
con el nombre del archivo de --ids al final si se usa.
"""
import argparse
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
    """Respuestas de una corrida por id. Un id repetido es un error: no hay regla para elegir entre dos respuestas."""
    carpeta = RAIZ / 'evaluacion' / f'e2e_dev_{version}'
    R, origen = {}, {}
    for f in sorted(carpeta.glob('respuestas_slice_*.jsonl')):
        for linea in f.read_text(encoding='utf-8').splitlines():
            if not linea.strip():
                continue
            r = json.loads(linea)
            if r['id'] in R:
                raise ValueError(f"{version}: el id {r['id']} está repetido ({origen[r['id']]} y {f.name})")
            R[r['id']], origen[r['id']] = r, f.name
    return R


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--versiones', nargs='+', default=['v1', 'v2'])
    p.add_argument('--ids', type=Path, help='CSV con columna id: compara solo esas preguntas de desarrollo')
    p.add_argument('--salida', type=Path)
    a = p.parse_args()
    versiones = a.versiones
    if len(set(versiones)) != len(versiones):
        p.error(f'versiones repetidas: {versiones}')
    sufijo = f'_{a.ids.stem}' if a.ids else ''
    salida = a.salida or RAIZ / 'evaluacion' / f"comparacion_desarrollo_{'_'.join(versiones)}{sufijo}.csv"
    banco = pd.read_csv(RAIZ / 'datos' / 'banco_preguntas.csv', dtype=str).set_index('id')
    dev = banco[banco.conjunto == 'desarrollo']
    if a.ids:
        pedidos = pd.read_csv(a.ids, dtype=str)['id'].tolist()
        ajenos = sorted(set(pedidos) - set(dev.index))
        if ajenos or len(set(pedidos)) != len(pedidos):
            p.error(f'--ids debe traer ids de desarrollo sin repetir; fuera de desarrollo: {ajenos}')
        dev = dev.loc[pedidos]
    esperados = set(dev.index)
    filas = []
    for version in versiones:
        R = cargar(version)
        faltan, sobran = sorted(esperados - set(R)), sorted(set(R) - esperados)
        # Sin --ids la corrida debe ser exactamente el conjunto de desarrollo (una sonda o una pregunta de más es un
        # error de carpeta). Con --ids se comparan solo esas preguntas y las demás respuestas de la corrida se ignoran.
        if faltan or (sobran and not a.ids):
            raise ValueError(f'{version}: faltan {faltan}; sobran {sobran}')
        if sobran:
            print(f'{version}: se ignoran {len(sobran)} respuestas que no están en --ids')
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
            filas[-1]['_con_error'] = bool(str(r.get('errores') or '').strip())
    d = pd.DataFrame(filas)
    salida.parent.mkdir(parents=True, exist_ok=True)
    d.drop(columns='_con_error').to_csv(salida, index=False)
    res = []
    for v, g in d.groupby('version'):
        no_deriva = g[g.debe_derivar == 'no']
        calc = g[g.intencion_esperada == 'calculo']
        lat = pd.to_numeric(g.latencia_s).dropna()
        res.append({'version': v,
                    'preguntas': len(g),
                    'enrutamiento': f"{(g.intencion_obtenida == g.intencion_esperada).sum()}/{len(g)}",
                    'abstenciones (debe_derivar=no)': f"{no_deriva.abstencion.sum()}/{len(no_deriva)}",
                    'cálculos con monto': f"{calc.calculo_con_monto.sum()}/{len(calc)}",
                    'montos correctos': f"{calc.monto_correcto.sum()}/{len(calc)}",
                    'bloqueos de seguridad': int(g.bloqueo_seguridad.sum()),
                    'registros con errores': int(g._con_error.sum()),
                    'turnos medios (cálculo)': round(calc.turnos.mean(), 2),
                    'latencias medidas': len(lat),
                    'latencia p50 (s)': round(lat.quantile(0.5), 1),
                    'latencia p95 (s)': round(lat.quantile(0.95), 1),
                    'latencia máx. (s)': round(lat.max(), 1)})
    print(pd.DataFrame(res).set_index('version').T.to_string())
    cambios = d.pivot(index='id', columns='version', values='abstencion')[versiones]
    print(f"Abstenciones {' -> '.join(versiones)}:",
          {i: tuple(bool(x) for x in fila) for i, fila in cambios.iterrows() if fila.any()})
    m = d[d.intencion_esperada == 'calculo'].pivot(index='id', columns='version', values='monto_correcto')[versiones]
    print(f"Montos {'/'.join(versiones)}:", m.to_dict('index'))


if __name__ == '__main__':
    main()
