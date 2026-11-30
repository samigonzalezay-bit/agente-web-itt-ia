"""Evidencia de recuperación real sin invocar el modelo generativo."""
import argparse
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

from config import QUICK_QUESTIONS, K, EMBEDDING_BACKEND
from rag_engine import get_engine

EXPECTED_PRIMARY = {
    'Aspirantes': ['/aspirantes/licenciatura', '/ofertaeducativa', '/aspirantes/licenciatura'],
    'Estudiantes regulares': ['/aviso/2026/325', '/vinculacion', '/ofertaeducativa'],
    'Egresados': ['/egresados', '/vinculacion/bolsatrabajo', '/sgc/sgc_2026/vi/itt-l-vi-19/proc/v0/itt-l-vi-19-pr-01.pdf'],
    'Docentes / Personal': ['/aviso/2026/327', '/personal/docsnormativos', '/personal'],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-write', action='store_true', help='No actualizar los registros de evidencia existentes')
    args = parser.parse_args()
    start = time.perf_counter()
    engine = get_engine()
    initialization = round(time.perf_counter() - start, 3)
    count = engine.store._collection.count()
    rows = []
    for profile, questions in QUICK_QUESTIONS.items():
        for question, expected in zip(questions, EXPECTED_PRIMARY[profile], strict=True):
            start = time.perf_counter()
            docs = engine.retrieve(question)
            assert 1 <= len(docs) <= K, question
            assert all(d.page_content.strip() for d in docs)
            assert all(urlparse(d.metadata['source']).hostname in
                       ['tepic.tecnm.mx', 'www.tepic.tecnm.mx', 'st03.tepic.tecnm.mx'] for d in docs)
            assert urlparse(docs[0].metadata['source']).path.lower().rstrip('/') == expected, question
            rows.append({'perfil': profile, 'pregunta': question,
                         'segundos': round(time.perf_counter() - start, 3),
                         'fragmentos': [{'fuente': d.metadata['source'], 'texto': d.page_content} for d in docs]})
    payload = {'fecha_utc': datetime.now(timezone.utc).isoformat(), 'indice': engine.fingerprint,
               'fragmentos_persistidos': count, 'inicializacion_s': initialization, 'casos': rows,
               'backend': EMBEDDING_BACKEND,
               'alcance': 'Valida recuperación real, procedencia y fuente primaria esperada; no exactitud factual ni generación.'}
    if args.no_write:
        print(f'{EMBEDDING_BACKEND}: {count} fragmentos; {len(rows)}/{len(rows)} consultas con fuente primaria esperada.')
        return
    (ROOT / 'resultados_recuperacion.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    md = f'# Validación real de recuperación ChromaDB\n\nFecha UTC: {payload["fecha_utc"]}\n\n'
    md += f'Índice reabierto: `{engine.fingerprint}` · {count} fragmentos persistidos · k={K}.\n\n'
    md += f'Corpus local y embeddings con {EMBEDDING_BACKEND}; no se invocó el modelo generativo.\n\n'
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
    checks['indice'] = f'Chroma con {EMBEDDING_BACKEND}: {count} fragmentos y {len(rows)}/{len(rows)} consultas con fuente principal esperada; hasta {K} fragmentos por consulta. No valida generación ni factualidad.'
    checks['recuperacion_fecha_utc'] = payload['fecha_utc']
    checks_path.write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding='utf-8')
    print(checks['indice'])


if __name__ == '__main__':
    main()
