"""Control estructural: índice exacto, paginación, enlaces y diapositivas."""
import hashlib
import json
import re
from pathlib import Path
from pypdf import PdfReader
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]


def main():
    pdf = PdfReader(ROOT/'entregables/Reporte_Proyecto_Final_IA_ITT.pdf')
    expected = 14 if (ROOT/'assets/interfaz_gradio_real.png').exists() else 13
    assert len(pdf.pages) == expected
    for n, page in enumerate(pdf.pages,1):
        assert f'Página {n} de {expected}' in page.extract_text()
    toc = pdf.pages[1].extract_text()
    for n in range(3,expected+1):
        title = pdf.pages[n-1].extract_text().splitlines()[1]
        assert title in toc, (n,title)
        assert re.search(re.escape(title)+r'\s*·\s*'+str(n)+r'\b',toc), (n,title)
    assert 'Referencias' in pdf.pages[-1].extract_text()
    assert 'https://github.com/samigonzalezay-bit/agente-web-itt-ia' in '\n'.join(p.extract_text() for p in pdf.pages)
    slides = Presentation(ROOT/'entregables/Presentacion_Proyecto_Final_IA_ITT.pptx')
    assert len(slides.slides) == 17
    timing = 0
    for n, slide in enumerate(slides.slides,1):
        texts = [s.text for s in slide.shapes if s.has_text_frame]
        assert f'{n:02d}' in texts
        notes = slide.notes_slide.notes_text_frame.text
        timing += float(re.search(r'Tiempo asignado: ([\d.]+)',notes).group(1))
        for shape in slide.shapes:
            assert shape.left >= 0 and shape.top >= 0
            assert shape.left + shape.width <= slides.slide_width + 100
            assert shape.top + shape.height <= slides.slide_height + 100
    assert timing == 30
    for record in json.loads((ROOT/'data/fuentes.json').read_text(encoding='utf-8')):
        if record.get('archivo'):
            assert hashlib.sha256((ROOT/'data'/record['archivo']).read_bytes()).hexdigest() == record['sha256']
    print(f'OK: {expected} páginas numeradas; índice exacto; referencias al final; GitHub; 17 slides numeradas; notas 25+5 min; fuentes íntegras.')


if __name__ == '__main__':
    main()
