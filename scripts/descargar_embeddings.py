"""Descarga explícita del mismo modelo de embeddings; valida SHA-256 de LFS."""
import hashlib
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
REPO = 'sentence-transformers/paraphrase-multilingual-mpnet-base-v2'
DEST = ROOT/'.models/paraphrase-multilingual-mpnet-base-v2'
FILES = {'1_Pooling/config.json','config.json','config_sentence_transformers.json','model.safetensors',
         'modules.json','sentence_bert_config.json','sentencepiece.bpe.model','special_tokens_map.json',
         'tokenizer.json','tokenizer_config.json'}


def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as file:
        for chunk in iter(lambda:file.read(4*1024*1024),b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    response=requests.get(f'https://huggingface.co/api/models/{REPO}?blobs=true',timeout=30)
    response.raise_for_status()
    info=response.json()
    revision=info['sha']
    DEST.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for item in info['siblings']:
        name=item['rfilename']
        if name not in FILES:
            continue
        path=DEST/name
        expected=item.get('lfs',{}).get('sha256')
        if path.exists() and expected and sha(path)==expected:
            print('Verificado existente:',name,flush=True)
            manifest.append({'archivo':name,'sha256':expected})
            continue
        path.parent.mkdir(parents=True,exist_ok=True)
        temporary=path.with_suffix(path.suffix+'.part')
        print('Descargando:',name,flush=True)
        with requests.get(f'https://huggingface.co/{REPO}/resolve/{revision}/{name}',stream=True,timeout=(20,90)) as r:
            r.raise_for_status()
            with temporary.open('wb') as file:
                for chunk in r.iter_content(4*1024*1024):
                    file.write(chunk)
        digest=sha(temporary)
        if expected and digest != expected:
            raise RuntimeError('SHA-256 no coincide: '+name)
        temporary.replace(path)
        manifest.append({'archivo':name,'sha256':digest})
    if len(manifest)!=len(FILES):
        raise RuntimeError('No se descargaron todos los archivos esperados.')
    payload={'modelo':REPO,'revision':revision,'archivos':manifest}
    (DEST/'.ready').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'embeddings_manifest.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Embeddings locales listos:',DEST,flush=True)


if __name__ == '__main__':
    main()
