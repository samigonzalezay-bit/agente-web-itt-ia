"""Verifica realmente pruebas unitarias, UI y endpoints sin requerir inferencia."""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def main():
    result = subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-p','test_*.py','-v'],
                            cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (ROOT/'registro_validacion.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
    if result.returncode:
        raise RuntimeError(result.stderr)
    from app import build_app, compare, ask, CSS
    from config import REFUSAL
    import gradio as gr
    assert ask('Dame recetas','Aspirantes') == REFUSAL
    assert compare('Dime el resultado de fútbol','Egresados')[:2] == (REFUSAL,REFUSAL)
    with patch('app.health', return_value=(False,'LM Studio no disponible (fallo simulado para prueba de UI)')):
        assert 'LM Studio' in ask('¿Qué carreras ofrece el ITT?','Aspirantes')
    demo = build_app()
    try:
        demo.launch(server_name='127.0.0.1', server_port=7861, prevent_thread_lock=True,
                    share=False, quiet=True, css=CSS, theme=gr.themes.Soft(primary_hue='blue'))
        r=requests.get('http://127.0.0.1:7861/config', timeout=15)
        r.raise_for_status()
        configuration=r.json()
        labels=[component.get('props',{}).get('label') for component in configuration['components']]
        assert 'Asistente virtual' in labels
        assert 'Evaluación técnica (RAG)' in labels
        (ROOT/'assets/gradio_config_verificada.json').write_text(json.dumps(configuration,ensure_ascii=False,indent=2),encoding='utf-8')
        path = ROOT/'validacion_tecnica.json'
        checks = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
        count = re.search(r'Ran (\d+) tests?', result.stderr)
        checks.update(fecha_utc=datetime.now(timezone.utc).isoformat(),
                      unitarias=f'{count[1]}/{count[1]} pruebas unitarias aprobadas.' if count else 'Pruebas unitarias aprobadas; consultar registro.',
                      interfaz='Arranque real Gradio en 127.0.0.1:7861; /config HTTP 200; dos pestañas verificadas; rechazo y manejo de desconexión comprobados.')
        checks.setdefault('indice', 'Pendiente de preparar embeddings y Chroma.')
        path.write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(checks,ensure_ascii=False,indent=2))
    finally:
        demo.close()


if __name__ == '__main__':
    main()
