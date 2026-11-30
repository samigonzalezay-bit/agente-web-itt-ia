"""Prueba comparativa secuencial. Nunca sustituye errores por respuestas simuladas."""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import PROFILES, QUICK_QUESTIONS, REFUSAL
from rag_engine import get_engine, health, in_domain, is_catalog_question

CASES = [(p, q) for p in PROFILES for q in QUICK_QUESTIONS[p]] + [
    ('Estudiantes regulares', '¿Dónde consulto residencias profesionales del ITT?'),
    ('Estudiantes regulares', '¿Dónde están los lineamientos de créditos complementarios del ITT?'),
    ('Fuera de dominio', 'Dame una receta de cocina para preparar pastel.'),
    ('Fuera de dominio', '¿Quién ganó el campeonato de fútbol?'),
    ('Fuera de dominio', 'Dame un diagnóstico y tratamiento de medicina.')]


def main():
    available, diagnostic = health()
    engine = None
    results = []
    for profile, question in CASES:
        start = time.perf_counter()
        row = {'perfil': profile, 'pregunta': question, 'sin_rag': None, 'con_rag': None,
               'fragmentos': '', 'estado': 'PENDIENTE', 'revision_factual': 'Requiere revisión humana'}
        try:
            if not in_domain(question):
                row.update(sin_rag=REFUSAL, con_rag=REFUSAL, estado='RECHAZO_FILTRO_OK',
                           fragmentos='No se invocó el LLM: evidencia del filtro, no del comportamiento generativo.')
            elif available:
                engine = engine or get_engine()
                a, b, fragments = engine.compare(question, profile)
                status = ('ORIENTACION_HISTORICA_CON_RAG' if '(historical_admission)' in fragments else
                          'CATALOGO_CON_RAG' if is_catalog_question(question) else 'EJECUTADA_LLM')
                row.update(sin_rag=a, con_rag=b, fragmentos=fragments, estado=status)
            else:
                row['fragmentos'] = diagnostic
        except Exception as exc:
            row.update(estado='ERROR', fragmentos=f'{type(exc).__name__}: {exc}')
        row['segundos'] = round(time.perf_counter() - start, 3)
        results.append(row)
    payload = {'fecha_utc': datetime.now(timezone.utc).isoformat(), 'servidor': diagnostic, 'casos': results}
    (ROOT / 'resultados_pruebas.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    md = f'# Pruebas comparativas ITT\n\nFecha UTC: {payload["fecha_utc"]}\n\n{diagnostic}\n\n'
    md += '## Resumen\n\n| Perfil | Pregunta | Estado | s |\n|---|---|---|---|\n'
    md += '\n'.join(f"| {r['perfil']} | {r['pregunta']} | {r['estado']} | {r['segundos']} |" for r in results)
    for i, row in enumerate(results, 1):
        md += f'\n\n## Caso {i}: {row["pregunta"]}\nPerfil: {row["perfil"]} · Estado: {row["estado"]}\n\n### SIN RAG\n{row["sin_rag"] or "PENDIENTE: no se generó respuesta."}\n\n### CON RAG\n{row["con_rag"] or "PENDIENTE: no se generó respuesta."}\n\n### Fragmentos / diagnóstico\n{row["fragmentos"]}\n\nRevisión factual: {row["revision_factual"]}\n'
    md += '\n## Interpretación\nEl rechazo del filtro no demuestra obediencia del modelo. Sin ejecuciones LLM no se puede afirmar superioridad del RAG ni medir exactitud, alucinaciones o latencia generativa. La suite es funcional y secuencial, no un benchmark de concurrencia. Revisión manual: comprobar respaldo literal de cada afirmación, vigencia, citas y rechazo exacto.\n'
    (ROOT / 'resultados_pruebas.md').write_text(md, encoding='utf-8')
    # Mantener actualizada la copia de entrega, sólo si estamos dentro de ella.
    if ROOT.parent.name == 'Entrega_Proyecto_Final_IA_ITT':
        (ROOT.parent / 'resultados_pruebas.md').write_text(md, encoding='utf-8')
    print(f'{len(results)} casos: {sum(r["estado"] == "EJECUTADA_LLM" for r in results)} LLM; {sum(r["estado"] == "RECHAZO_FILTRO_OK" for r in results)} rechazos de filtro; restantes pendientes/errores.')


if __name__ == '__main__':
    main()
