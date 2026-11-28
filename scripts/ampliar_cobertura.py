"""Amplía retículas y procedimientos 2026 sin confundir otros planteles."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from recopilar_fuentes import capture
from completar_documentos import pdf_capture

ROOT = Path(__file__).resolve().parents[1]


if __name__ == '__main__':
    path = ROOT / 'data/fuentes.json'
    records = json.loads(path.read_text(encoding='utf-8'))
    offers = next(r for r in records if r['url'].endswith('/ofertaeducativa'))
    urls = [a['url'] for a in offers['links'] if '/ofertaeducativa/licenciatura/' in a['url']]
    urls += ['https://tepic.tecnm.mx/tecnologico/sgc/VI', 'https://tepic.tecnm.mx/tecnologico/sgc/AC']
    with ThreadPoolExecutor(max_workers=5) as pool:
        added = list(pool.map(capture, urls))
    records.extend(added)
    pdfs = {'https://st03.tepic.tecnm.mx/sgc/SGC_2026/VI/ITT-L-VI-19/PROC/V0/ITT-L-VI-19-PR-01.pdf': 'Seguimiento de egresados · SGC 2026'}
    terms = ['reticula', 'retícula', 'social', 'residenc', 'complement', 'titul', 'egresad']
    for r in added:
        for a in r.get('links', []):
            if a['url'].endswith('.pdf') and 'tepic.tecnm.mx' in a['url'] and any(t in (a['texto']+a['url']).lower() for t in terms):
                pdfs[a['url']] = a['texto']
    known = {r['url'] for r in records}
    with ThreadPoolExecutor(max_workers=5) as pool:
        records.extend(pool.map(pdf_capture, [(u,t) for u,t in pdfs.items() if u not in known]))
    path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Fuentes verificadas:', sum(r.get('status') == 200 for r in records))
    print('\n'.join(r['url']+': '+str(r.get('status',r.get('error'))) for r in records[21:]))
