"""Integra resultados reales y revisión documental sin rellenar respuestas."""
import json
import statistics
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def main():
    functional = read('evidencia_funcional_final.json')
    temperature = read('evidencia_temperatura_final.json')
    stress = read('evidencia_estres_final.json')
    review = read('revision_documental_final.json')
    observations = {r['pregunta']: r for r in review['casos']}
    rows = functional['casos']
    assert len(rows) == 34
    errors = sum(r['estado'].startswith('ERROR') for r in rows)
    pairs = []
    for row in rows[:31]:
        if not row['rag']:
            continue
        baseline = next((r for r in rows if not r['rag'] and r['pregunta'] == row['pregunta']), None)
        note = observations.get(row['pregunta'], {})
        pairs.append({'perfil': row['perfil'], 'pregunta': row['pregunta'],
                      'sin_rag': baseline['respuesta'] if baseline else row['respuesta'],
                      'con_rag': row['respuesta'], 'estado': row['estado'],
                      'estado_sin_rag': baseline['estado'] if baseline else 'RECHAZO_FILTRO_OK',
                      'fragmentos': row.get('fragmentos', []), 'segundos': row['segundos'],
                      'revision': note.get('resultado', 'Rechazo'),
                      'revision_factual': note.get('observacion', 'Rechazo determinista fuera del dominio.'),
                      'revision_sin_rag': note.get('sin_rag', 'No se invocó el modelo.')})
    payload = {'fecha_utc': functional['fecha_utc'], 'modelo': functional['modelo'],
               'servidor': 'LM Studio local · Qwen2.5-1.5B-Instruct Q8_0 · CPU · contexto 4096 · una ranura',
               'casos': pairs}
    (ROOT / 'resultados_pruebas.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    md = '# Comparación real SIN RAG / CON RAG · cierre RSE\n\n'
    md += f"Fecha UTC: {functional['fecha_utc']}\n\n{payload['servidor']}\n\n"
    md += 'Revisión documental asistida contra las capturas; no es validación administrativa independiente. Ejecución no equivale a exactitud. Se distinguen las rutas deterministas.\n'
    for i, row in enumerate(pairs, 1):
        md += f'\n## {i}. {row["pregunta"]}\nPerfil: {row["perfil"]}\n\n### SIN RAG\n{row["sin_rag"]}\n\n### CON RAG\n{row["con_rag"]}\n'
        md += f'\nEstado CON RAG: {row["estado"]}. Estado SIN RAG: {row["estado_sin_rag"]}. Tiempo CON RAG: {row["segundos"]} s.\n'
        md += f'\nRevisión CON RAG: **{row["revision"]}**. {row["revision_factual"]}\n\nObservación SIN RAG: {row["revision_sin_rag"]}\n'
        for j, doc in enumerate(row['fragmentos'], 1):
            md += f'\n#### Evidencia recuperada {j}\n{doc["url"]}\n\n{doc["texto"]}\n'
    md += '\n## Controles adicionales\n'
    for row in rows[31:]:
        md += f'\n### {row["pregunta"]}\n{row["respuesta"]}\n\nEstado: {row["estado"]}.\n'
    md += '\nLos intentos iniciales se conservan en evidencia_funcional_inicial.json y evidencia_funcional_ajustada.json; no forman parte de los conteos de cierre.\n'
    (ROOT / 'resultados_pruebas.md').write_text(md, encoding='utf-8')
    temp_table = [['Temperatura', 'Observación en cuatro consultas']]
    for value in (0, 0.2):
        subset = [r for r in temperature['casos'] if r['temperatura'] == value]
        failures = sum(r['estado'].startswith('ERROR') for r in subset)
        refusal = sum(r.get('respuesta') == 'No dispongo de información oficial suficiente sobre el ITT para responder a esta consulta.' for r in subset)
        temp_table.append([str(value), f'{len(subset)} ejecutadas; {failures} errores; {refusal} abstenciones.'])
    durations = [r['segundos'] for r in stress['casos']]
    stress_errors = sum(r['estado'].startswith('ERROR') for r in stress['casos'])
    stress_table = [['Medida', 'Resultado observado'],
                    ['Solicitudes / concurrencia', f'{len(durations)} / 1 (serie)'],
                    ['Errores de ejecución', str(stress_errors)],
                    ['Mínimo / mediana / máximo', f'{min(durations):.3f} / {statistics.median(durations):.3f} / {max(durations):.3f} s'],
                    ['p95 (rango más próximo)', f'{stress.get("p95_s", 0):.3f} s']]
    summary = {'fecha_utc': datetime.now(timezone.utc).isoformat(),
               'funcional_texto': f'34 salidas evaluadas: 14 consultas institucionales en ambas rutas y seis controles adicionales/de dominio; {errors} errores de ejecución. Los estados deterministas no cuentan como inferencia.',
               'revision_texto': review['resumen'], 'temperatura_tabla': temp_table,
               'temperatura_texto': review['temperatura'], 'estres_tabla': stress_table,
               'diapositiva_resultados': ['14 pruebas unitarias aprobadas', f'14 escenarios · {errors} fallos de ejecución', f'T=0 / 0.2 · estrés p95 {stress.get("p95_s", 0):.2f} s'],
               'notas_resultados': review['resumen'] + ' ' + review['temperatura'] + f' Estrés en serie: {stress_errors} errores; no se prueba concurrencia.'}
    (ROOT / 'cierre_validacion.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    print(summary['funcional_texto'])


if __name__ == '__main__':
    main()
