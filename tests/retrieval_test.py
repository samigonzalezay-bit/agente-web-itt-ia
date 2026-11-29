"""Evidencia de recuperación real sin invocar el modelo generativo."""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['ITT_OFFLINE'] = '1'
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'

from config import QUICK_QUESTIONS, K
from rag_engine import get_engine


def main():
    start = time.perf_counter()
    engine = get_engine()
    initialization = round(time.perf_counter() - start, 3)
    count = engine.store._collection.count()
    rows = []
    for profile, questions in QUICK_QUESTIONS.items():
        for question in questions:
            start = time.perf_counter()
            docs = engine.retrieve(question)
            assert len(docs) == K
            assert all(d.page_content.strip() for d in docs)
            assert all(urlparse(d.metadata['source']).hostname in
                       ['tepic.tecnm.mx', 'www.tepic.tecnm.mx', 'st03.tepic.tecnm.mx'] for d in docs)
            rows.append({'perfil': profile, 'pregunta': question,
                         'segundos': round(time.perf_counter() - start, 3),
                         'fragmentos': [{'fuente': d.metadata['source'], 'texto': d.page_content} for d in docs]})
    payload = {'fecha_utc': datetime.now(timezone.utc).isoformat(), 'indice': engine.fingerprint,
               'fragmentos_persistidos': count, 'inicializacion_s': initialization, 'casos': rows,
               'alcance': 'Valida recuperación real y procedencia, NO exactitud factual ni generación.'}
    (ROOT / 'resultados_recuperacion.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    md = f'# Validación real de recuperación ChromaDB\n\nFecha UTC: {payload["fecha_utc"]}\n\n'
    md += f'Índice reabierto: `{engine.fingerprint}` · {count} fragmentos persistidos · k={K}.\n\n'
    md += 'Embeddings y corpus locales; HF_HUB_OFFLINE=1, TRANSFORMERS_OFFLINE=1 e ITT_OFFLINE=1. No se llamó a LM Studio.\n\n'
    md += '| Perfil | Consulta | Fragmentos | s |\n|---|---|---|---|\n'
    md += '\n'.join(f'| {r["perfil"]} | {r["pregunta"]} | {len(r["fragmentos"])} | {r["segundos"]} |' for r in rows)
    for i, row in enumerate(rows, 1):
        md += f'\n\n## {i}. {row["pregunta"]}\n'
        for n, fragment in enumerate(row['fragmentos'], 1):
            md += f'\n### Fragmento {n}\nFuente: {fragment["fuente"]}\n\n{fragment["texto"]}\n'
    md += '\n## Interpretación\nRecuperar cuatro fragmentos no prueba que contengan la respuesta ni que el LLM los respete. Revisar pertinencia, vigencia y respaldo; no se mide recall sin un conjunto etiquetado.\n'
    (ROOT / 'resultados_recuperacion.md').write_text(md, encoding='utf-8')
    checks_path = ROOT / 'validacion_tecnica.json'
    checks = json.loads(checks_path.read_text(encoding='utf-8')) if checks_path.exists() else {}
    checks['indice'] = f'Embeddings descargados y verificados; ChromaDB reabierto sin Internet: {count} fragmentos, {len(rows)}/{len(rows)} consultas con k={K} y fuentes oficiales. No valida generación ni pertinencia factual.'
    checks['recuperacion_fecha_utc'] = payload['fecha_utc']
    checks_path.write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding='utf-8')
    print(checks['indice'])


if __name__ == '__main__':
    main()
