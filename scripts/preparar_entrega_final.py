"""Prepara un paquete limpio con nombres de entrega del equipo RSE."""
import hashlib
import shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
NAME = 'Inteligencia Artificial-RSE-Proyecto'
DEST = ROOT.parent.parent / NAME


def main():
    DEST.mkdir(exist_ok=True)
    mapping = {
        ROOT / 'entregables/Reporte_Proyecto_Final_IA_ITT.pdf': DEST / (NAME + '.pdf'),
        ROOT / 'entregables/Presentacion_Proyecto_Final_IA_ITT.pptx': DEST / (NAME + '.pptx'),
        ROOT / 'GUIA_PARA_EXPONER.md': DEST / 'Guia_para_exponer-RSE.md',
        ROOT / 'REVISION_RUBRICA.md': DEST / 'Revision_de_rubrica-RSE.md',
    }
    for source, target in mapping.items():
        shutil.copy2(source, target)
    instructions = f'''ENTREGA DEL PROYECTO FINAL · INTELIGENCIA ARTIFICIAL · EQUIPO RSE

Asunto del correo: {NAME}

Adjuntar:
1. {NAME}.pdf (reporte).
2. {NAME}.pptx (presentación con notas).
3. {NAME}.zip (código, evidencias y copia de los documentos).

Repositorio: https://github.com/samigonzalezay-bit/agente-web-itt-ia

El ZIP no incluye .venv, pesos ni Chroma: se preparan siguiendo codigo/README.md.
La demostración requiere LM Studio con Qwen y Nomic, el servidor local activo y
el índice preparado. Se incluyen resultados reales; no sustituyen la demo en vivo.

Guia_para_exponer-RSE.md y Revision_de_rubrica-RSE.md son apoyos para el equipo.
No se ha enviado ningún correo desde este proceso.
'''
    (DEST / 'LEEME_ENTREGA.txt').write_text(instructions, encoding='utf-8')
    email = f'''ASUNTO:
{NAME}

CUERPO:
Buen día, profesor Becerra:

Adjuntamos el reporte, la presentación y el código fuente de nuestro proyecto final
«Agente Web de Asistencia Institucional para el ITT», de Inteligencia Artificial,
grupo 5A, equipo RSE.

Repositorio: https://github.com/samigonzalezay-bit/agente-web-itt-ia

Integrantes:
Gonzalez Ayala Saul Miguel
Gonzalez Nonato Nelly Esmeralda
Zapien Garcia Roberto Manuel

Saludos cordiales.
Equipo RSE
'''
    (DEST / 'Correo_para_copiar.txt').write_text(email, encoding='utf-8')
    excluded = {'.git', '.venv', '.models', '.chroma', '__pycache__', '.cache',
                'entregables', 'exportacion', '.env'}
    archive = DEST / (NAME + '.zip')
    with ZipFile(archive, 'w', ZIP_DEFLATED) as z:
        for path in sorted(ROOT.rglob('*')):
            relative = path.relative_to(ROOT)
            if (path.is_file() and not any(part in excluded for part in relative.parts)
                    and path.suffix not in {'.pyc', '.log', '.tmp'}):
                z.write(path, 'codigo/' + relative.as_posix())
        for path in mapping.values():
            z.write(path, path.name)
        z.write(DEST / 'LEEME_ENTREGA.txt', 'LEEME_ENTREGA.txt')
    with ZipFile(archive) as z:
        assert z.testzip() is None
        assert not any('/.venv/' in n or '/.models/' in n or '/.git/' in n for n in z.namelist())
    names = [NAME + ext for ext in ('.pdf', '.pptx', '.zip')]
    (DEST / 'SHA256.txt').write_text('\n'.join(
        hashlib.sha256((DEST / n).read_bytes()).hexdigest() + '  ' + n for n in names) + '\n', encoding='utf-8')
    print('Entrega:', DEST)
    for name in names:
        print(name, (DEST / name).stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
