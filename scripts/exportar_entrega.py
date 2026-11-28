"""Exporta sólo archivos de entrega; ZIP sin pesos, cachés ni entorno virtual."""
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT.parent if ROOT.parent.name == 'Entrega_Proyecto_Final_IA_ITT' else ROOT/'exportacion'


def main():
    DEST.mkdir(exist_ok=True)
    for item in (ROOT/'entregables').iterdir():
        if item.is_file():
            shutil.copy2(item,DEST/item.name)
    shutil.copy2(ROOT/'resultados_pruebas.md',DEST/'resultados_pruebas.md')
    archive=DEST/'Codigo_Fuente_ITT.zip'
    excluded={'.git','.venv','.chroma','.models','.env','__pycache__','.cache','exportacion'}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for path in ROOT.rglob('*'):
            relative=path.relative_to(ROOT)
            if path.is_file() and not any(p in excluded for p in relative.parts) and path.suffix not in ['.pyc','.log','.tmp']:
                z.write(path,Path('agente-web-itt-ia')/relative)
    names=['Reporte_Proyecto_Final_IA_ITT.pdf','Presentacion_Proyecto_Final_IA_ITT.pptx','resultados_pruebas.md','Codigo_Fuente_ITT.zip']
    content='\n'.join(hashlib.sha256((DEST/name).read_bytes()).hexdigest()+'  '+name for name in names)+'\n'
    (DEST/'SHA256_ENTREGABLES.txt').write_text(content,encoding='utf-8')
    print('Entrega exportada:',DEST)
    print('ZIP:',round(archive.stat().st_size/1024/1024,2),'MB; no incluye .venv, .chroma ni pesos de modelos.')


if __name__ == '__main__':
    main()
