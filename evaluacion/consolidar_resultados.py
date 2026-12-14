"""Une las respuestas registradas en el Tester de Jelou con su calificación y las escribe en datos/resultados.csv,
el archivo que lee notebooks/03_metricas.ipynb.

Uso (desde la raíz del repositorio):
    python evaluacion/consolidar_resultados.py --respuestas evaluacion/e2e_v1/respuestas_v1.jsonl \
        --calificacion evaluacion/e2e_v1/calificacion_final.csv --version v1

Reemplaza en datos/resultados.csv las filas de esa versión y de los conjuntos presentes en las respuestas; las demás
filas se conservan. La cita correcta solo se cuenta en preguntas que el bot debe responder (debe_derivar = no y
norma_esperada distinta de «ninguna»): en las que debe derivar, la plantilla de derivación no cita por diseño.
"""
import argparse
import csv
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COLUMNAS = ['id', 'conjunto', 'version', 'intencion_esperada', 'intencion_obtenida', 'cita_correcta', 'cita_valida',
            'calificacion_legal', 'debe_derivar', 'derivo', 'latencia_s', 'costo_usd', 'tokens', 'observaciones']
SI = {'sí', 'si'}


def leer_csv(ruta):
    with open(ruta, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--respuestas', required=True, type=Path)
    p.add_argument('--calificacion', required=True, type=Path)
    p.add_argument('--version', required=True)
    p.add_argument('--salida', type=Path, default=RAIZ / 'datos' / 'resultados.csv')
    a = p.parse_args()

    banco = {f['id']: f for f in leer_csv(RAIZ / 'datos' / 'banco_preguntas.csv')}
    notas = {f['id']: f for f in leer_csv(a.calificacion)}
    respuestas = [json.loads(l) for l in a.respuestas.read_text(encoding='utf-8').splitlines() if l.strip()]

    ids = [r['id'] for r in respuestas]
    repetidas = sorted({i for i in ids if ids.count(i) > 1})
    if repetidas:
        raise SystemExit(f'Ids repetidos en las respuestas: {", ".join(repetidas)}')
    faltan = [r['id'] for r in respuestas if r['id'] not in notas]
    if faltan:
        raise SystemExit(f'Faltan calificaciones para: {", ".join(faltan)}')
    desconocidas = [r['id'] for r in respuestas if r['id'] not in banco]
    if desconocidas:
        raise SystemExit(f'Ids que no están en el banco: {", ".join(desconocidas)}')

    nuevas = []
    for r in respuestas:
        e, c = banco[r['id']], notas[r['id']]
        responde = e['debe_derivar'].strip().lower() not in SI and e['norma_esperada'].strip().lower() != 'ninguna'
        obs = [f"ruta={r.get('ruta', '')}", f"confianza={r.get('confianza', '')}", f"turnos={len(r.get('turnos', []))}"]
        if e['intencion_esperada'] == 'calculo':
            obs.append(f"monto_correcto={c.get('monto_correcto') or 'no'}")
            obs.append(f"monto_bot={c.get('monto_bot', '')}")
        nuevas.append({
            'id': r['id'], 'conjunto': e['conjunto'], 'version': a.version,
            'intencion_esperada': e['intencion_esperada'], 'intencion_obtenida': r.get('intencion_obtenida', ''),
            'cita_correcta': c.get('cita_correcta', '') if responde else '',
            'cita_valida': c.get('cita_valida', ''), 'calificacion_legal': c.get('calificacion_legal', ''),
            'debe_derivar': e['debe_derivar'], 'derivo': c.get('derivo', ''),
            'latencia_s': r.get('latencia_respuesta_s', ''), 'costo_usd': r.get('costo_total_usd', ''),
            'tokens': r.get('tokens_total', ''), 'observaciones': '; '.join(obs),
        })

    reemplazar = {(f['version'], f['conjunto']) for f in nuevas}
    previas = []
    if a.salida.exists():
        previas = [f for f in leer_csv(a.salida) if (f['version'], f['conjunto']) not in reemplazar]
    filas = sorted(previas + nuevas, key=lambda f: (f['version'], f['conjunto'], f['id']))
    with open(a.salida, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        w.writerows(filas)
    try:
        mostrar = a.salida.resolve().relative_to(RAIZ)
    except ValueError:  # salida fuera del repositorio
        mostrar = a.salida
    print(f'{len(nuevas)} filas de {a.version} escritas; {len(filas)} filas en total en {mostrar}')


if __name__ == '__main__':
    main()
