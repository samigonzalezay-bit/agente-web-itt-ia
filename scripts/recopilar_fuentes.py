"""Captura reproducible de páginas oficiales; conserva procedencia y enlaces."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://tepic.tecnm.mx'


def capture(url):
    try:
        r = requests.get(url, timeout=25)
        r.raise_for_status()
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.text, 'html.parser')
        links = [{'texto': a.get_text(' ', strip=True), 'url': urljoin(url, a['href'])}
                 for a in soup.select('a[href]')]
        for tag in soup.select('script,style,nav,header,footer'):
            tag.decompose()
        text = '\n'.join(line.strip() for line in soup.get_text('\n').splitlines() if line.strip())
        stamp = datetime.now(timezone.utc).isoformat()
        name = hashlib.sha256(url.encode()).hexdigest()[:12] + '.md'
        content = f'# Fuente oficial ITT\nURL: {url}\nConsulta UTC: {stamp}\nHTTP: {r.status_code}\n\n{text}\n\n## Enlaces publicados\n'
        content += '\n'.join(f"- {a['texto']}: {a['url']}" for a in links if a['texto'])
        (ROOT / 'data' / name).write_bytes(content.encode('utf-8'))
        return {'url': url, 'status': r.status_code, 'archivo': name, 'consulta': stamp,
                'sha256': hashlib.sha256((ROOT / 'data' / name).read_bytes()).hexdigest(), 'links': links}
    except Exception as exc:
        return {'url': url, 'error': str(exc)}


def main():
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'assets').mkdir(exist_ok=True)
    seeds = [BASE + p for p in ['/aspirantes', '/estudiantes', '/egresados', '/personal',
             '/ofertaeducativa', '/vinculacion', '/tecnologico/calendario/',
             '/tecnologico/sgc', '/aviso/2026/325', '/aviso/2026/327', '/aspirantes/licenciatura']]
    with ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(capture, seeds))
        extra = set()
        terms = ['admisi', 'ficha', 'residenc', 'social', 'complement', 'titul', 'bolsa',
                 'seguimiento', 'retícula', 'reticula', 'normativ', 'reinscri']
        for rec in records:
            for a in rec.get('links', []):
                if urlparse(a['url']).hostname in ['tepic.tecnm.mx', 'www.tepic.tecnm.mx', 'st03.tepic.tecnm.mx'] and any(t in (a['texto'] + a['url']).lower() for t in terms) and not a['url'].lower().endswith(('.pdf', '.jpg', '.png')):
                    extra.add(a['url'])
        records += list(pool.map(capture, sorted(extra - set(seeds))[:30]))
    for name, url in {'logo_tecnm.png': 'https://st03.tepic.tecnm.mx/images/TecNM-140w.png',
                      'logo_itt.png': 'https://st03.tepic.tecnm.mx/images/ittepic-135w.png'}.items():
        r = requests.get(url, timeout=25)
        r.raise_for_status()
        (ROOT / 'assets' / name).write_bytes(r.content)
    (ROOT / 'data' / 'fuentes.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps([{k: v for k, v in r.items() if k not in ['links', 'sha256']} for r in records], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
