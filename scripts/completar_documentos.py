"""Extrae PDF y documentos incrustados publicados por el portal oficial."""
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from recopilar_fuentes import capture

ROOT = Path(__file__).resolve().parents[1]


def pdf_capture(item):
    url, title = item
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        reader = PdfReader(io.BytesIO(r.content))
        text = '\n\n'.join(f'Página {i}\n{p.extract_text() or "[Sin capa de texto: requiere OCR]"}' for i, p in enumerate(reader.pages, 1))
        name = hashlib.sha256(url.encode()).hexdigest()[:12] + '.md'
        stamp = datetime.now(timezone.utc).isoformat()
        body = f'# {title}\nURL: {url}\nConsulta UTC: {stamp}\nHTTP: 200\nNota: documento publicado por ITT; comprobar periodo y aplicabilidad.\n\n{text}'
        (ROOT / 'data' / name).write_bytes(body.encode('utf-8'))
        return {'url': url, 'status': 200, 'archivo': name, 'consulta': stamp, 'tipo': 'pdf', 'sha256': hashlib.sha256((ROOT / 'data' / name).read_bytes()).hexdigest(), 'links': []}
    except Exception as exc:
        return {'url': url, 'error': str(exc)}


if __name__ == '__main__':
    path = ROOT / 'data' / 'fuentes.json'
    records = json.loads(path.read_text(encoding='utf-8'))
    targets = {}
    terms = ['complement', 'social', 'residenc', 'titul', 'reticula', 'lineamientos del tecnm']
    for rec in records:
        for a in rec.get('links', []):
            if a['url'].lower().endswith('.pdf') and any(t in (a['texto'] + a['url']).lower() for t in terms) and '2007' not in a['url']:
                targets[a['url']] = a['texto']
    # Los trámites de egresados/admisión se insertan como iframe y no como enlaces.
    for rec in records[:11]:
        r = requests.get(rec['url'], timeout=20)
        soup = BeautifulSoup(r.content, 'html.parser')
        for tag in soup.select('iframe[src],object[data],embed[src]'):
            url = urljoin(rec['url'], tag.get('src') or tag.get('data'))
            if urlparse(url).hostname and urlparse(url).hostname.endswith('tepic.tecnm.mx'):
                if '.pdf' in url.lower():
                    targets[url] = 'Documento oficial incrustado: ' + rec['url']
                elif url.endswith('.html'):
                    records.append(capture(url))
    with ThreadPoolExecutor(max_workers=5) as pool:
        records.extend(pool.map(pdf_capture, targets.items()))
    # Un PDF no se pasa a WebBaseLoader: se usa su extracción local verificada.
    path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps([{k: v for k, v in x.items() if k in ['url', 'status', 'error']} for x in records[16:]], ensure_ascii=False, indent=2))
