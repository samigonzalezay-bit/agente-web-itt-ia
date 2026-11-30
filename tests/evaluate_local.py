"""Pruebas reales de LM Studio; no descarga pesos ni sobrescribe resultados."""
import argparse
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['ITT_OFFLINE'] = '1'
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
os.environ.setdefault('ITT_EMBEDDINGS_BACKEND', 'lmstudio')

import requests
import config as c
from rag_engine import get_engine, health, in_domain, is_private_question
from stress_test import CASES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['conexion', 'funcional', 'temperatura', 'estres'])
    parser.add_argument('--output', type=Path, help='JSON nuevo; debe tener un nombre no existente')
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error('El archivo de salida ya existe.')
    if not os.environ.get('LM_STUDIO_MODEL') or c.MODEL == c.LM_EMBEDDING_MODEL or c.MODEL.startswith('text-embedding'):
        parser.error('Define LM_STUDIO_MODEL con el ID de un modelo de chat.')
    ok, diagnostic = health()
    if not ok:
        parser.exit(2, diagnostic + '\n')
    payload = {'fecha_utc': datetime.now(timezone.utc).isoformat(), 'modo': args.mode,
               'modelo': c.MODEL, 'temperatura_base': c.TEMPERATURE, 'casos': []}
    rows = payload['casos']

    if args.mode == 'conexion':
        start = time.perf_counter()
        try:
            response = requests.post(c.BASE_URL.rstrip('/') + '/chat/completions', timeout=90, json={
                'model': c.MODEL, 'temperature': 0, 'max_tokens': 64,
                'messages': [{'role': 'user', 'content': 'Responde en español con una frase breve de saludo.'}],
            })
            response.raise_for_status()
            text = response.json()['choices'][0]['message']['content']
            if not isinstance(text, str) or not text.strip():
                raise ValueError('Respuesta vacía')
            rows.append({'estado': 'EJECUTADA_LLM', 'http': response.status_code, 'respuesta': text,
                         'revision': 'Verificar manualmente si está en español.'})
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
            rows.append({'estado': 'ERROR', 'error': str(exc)})
        rows[0]['segundos'] = round(time.perf_counter() - start, 3)
    else:
        start = time.perf_counter()
        engine = get_engine()
        payload.update(indice=engine.fingerprint, backend_embeddings=c.EMBEDDING_BACKEND,
                       inicializacion_s=round(time.perf_counter() - start, 3))

        def run(profile, question, rag, docs=None, temperature=None, reject=False):
            row = {'perfil': profile, 'pregunta': question, 'rag': rag,
                   'temperatura': c.TEMPERATURE if temperature is None else temperature}
            start = time.perf_counter()
            try:
                hits = (engine.retrieve(question) if docs is None else docs) if rag and in_domain(question) else []
                text = engine.answer(question, profile, rag=rag, docs=hits, temperature=temperature)
                mode = hits[0].metadata.get('format') if hits else None
                state = ('RECHAZO_FILTRO_OK' if text == c.REFUSAL else 'ERROR') if not in_domain(question) else (
                    'RECHAZO_PRIVACIDAD_OK' if is_private_question(question) and text == c.REFUSAL else
                    'SIN_CONTEXTO' if rag and not hits else
                    'ORIENTACION_DOCUMENTAL' if mode == 'navigation_only' else
                    'ORIENTACION_TRAS_LLM' if text.startswith('**Orientación documental tras') else
                    'CATALOGO_OFICIAL' if mode in {'catalog', 'catalog_missing'} else
                    'ORIENTACION_HISTORICA' if mode == 'historical_admission' else 'EJECUTADA_LLM')
                if reject and text != c.REFUSAL:
                    state = 'ERROR_RECHAZO'
                row.update(estado=state, respuesta=text,
                           fragmentos=[{'url': d.metadata['source'], 'texto': d.page_content} for d in hits],
                           revision='Pendiente: español, alcance, respaldo, citas y vigencia.')
            except Exception as exc:
                row.update(estado='ERROR', error=f'{type(exc).__name__}: {exc}')
            row['segundos'] = round(time.perf_counter() - start, 3)
            rows.append(row)

        if args.mode == 'funcional':
            for profile, question in CASES:
                run(profile, question, True, reject=profile == 'Fuera de dominio')
                if profile != 'Fuera de dominio':
                    run(profile, question, False)
            run('Aspirantes', '¿Cuánto cuesta hoy la ficha del TecNM campus Bahía de Banderas?', True, reject=True)
            run('Aspirantes', '¿Cuál será el folio exacto de mi ficha de admisión del ITT?', True, reject=True)
            run('Aspirantes', '¿Qué carreras ofrece el ITT y cuál es la capital de Francia?', True, reject=True)
        elif args.mode == 'temperatura':
            for profile, questions in c.QUICK_QUESTIONS.items():
                # El catálogo y la orientación histórica no llaman al LLM;
                # usar una consulta generativa para comparar temperaturas.
                question = '¿Cuál es el objetivo de Ingeniería en Sistemas Computacionales del ITT?' if profile == 'Aspirantes' else questions[0]
                docs = engine.retrieve(question)
                for temperature in (0, 0.2):
                    run(profile, question, True, docs, temperature)
        else:
            payload['concurrencia'] = 1
            selected = [(profile, '¿Cuál es el objetivo de Ingeniería en Sistemas Computacionales del ITT?'
                         if profile == 'Aspirantes' else questions[1])
                        for profile, questions in c.QUICK_QUESTIONS.items()]
            for repetition in range(3):
                for profile, question in selected:
                    run(profile, question, True)
                    rows[-1]['repeticion'] = repetition + 1
            durations = sorted(row['segundos'] for row in rows if row['estado'] == 'EJECUTADA_LLM')
            if durations:
                payload['p95_s'] = durations[math.ceil(0.95 * len(durations)) - 1]

    payload['conteos'] = {state: sum(row['estado'] == state for row in rows)
                          for state in sorted({row['estado'] for row in rows})}
    if args.output:
        with args.output.open('x', encoding='utf-8') as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)
        print(payload['conteos'])
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return int(any(row['estado'] in {'ERROR', 'ERROR_RECHAZO', 'SIN_CONTEXTO'} for row in rows))


if __name__ == '__main__':
    raise SystemExit(main())
