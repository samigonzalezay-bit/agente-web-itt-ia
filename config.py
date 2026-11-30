"""Configuración reproducible del asistente institucional."""
import json
import os
from pathlib import Path

for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(variable, '1')

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'data'
CHROMA_DIR = ROOT / '.chroma'
BASE_URL = os.getenv('LM_STUDIO_BASE_URL', 'http://127.0.0.1:1234/v1')
MODEL = os.getenv('LM_STUDIO_MODEL', 'qwen2.5-1.5b-instruct')
TEMPERATURE = float(os.getenv('ITT_TEMPERATURE', '0'))
MAX_OUTPUT_TOKENS = 384
CONTEXT_TEXT_BUDGET = 3000  # Caracteres de evidencia; el servidor mide los tokens reales.
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
K = 4
EMBEDDING_MODEL = 'sentence-transformers/paraphrase-multilingual-mpnet-base-v2'
EMBEDDING_BACKEND = os.getenv('ITT_EMBEDDINGS_BACKEND', 'lmstudio').lower()
LM_EMBEDDING_MODEL = os.getenv('ITT_LM_EMBEDDING_MODEL', 'text-embedding-nomic-embed-text-v1.5')
OFFICIAL_HOSTS = frozenset({'tepic.tecnm.mx', 'www.tepic.tecnm.mx', 'st03.tepic.tecnm.mx'})
# Se puede fijar una carpeta descargada para ejecutar totalmente sin Internet.
_LOCAL_EMBEDDINGS = ROOT / '.models/paraphrase-multilingual-mpnet-base-v2'
EMBEDDING_PATH = os.getenv('ITT_EMBEDDINGS_PATH', str(_LOCAL_EMBEDDINGS) if (_LOCAL_EMBEDDINGS / '.ready').exists() else EMBEDDING_MODEL)
OFFLINE = os.getenv('ITT_OFFLINE', '0') == '1'
URLS = list(dict.fromkeys(r['url'] for r in json.loads((DATA_DIR / 'fuentes.json').read_text(encoding='utf-8')) if r.get('status') == 200 and r.get('tipo') != 'pdf'))
REFUSAL = 'No dispongo de información oficial suficiente sobre el ITT para responder a esta consulta.'
IDENTITY = ('Soy el Asistente Virtual ITT, desarrollado por estudiantes de Ingeniería en Sistemas '
            'Computacionales del Instituto Tecnológico de Tepic. Soy un proyecto académico.')
PROFILES = ['Aspirantes', 'Estudiantes regulares', 'Egresados', 'Docentes / Personal']
QUICK_QUESTIONS = {
    'Aspirantes': ['¿Dónde consulto la convocatoria de admisión del ITT?', '¿Qué carreras ofrece el ITT?', '¿Qué requisitos oficiales se publican para aspirantes del ITT?'],
    'Estudiantes regulares': ['¿Dónde consulto la reinscripción del ITT?', '¿Cómo inicio el servicio social en el ITT?', '¿Dónde encuentro las retículas del ITT?'],
    'Egresados': ['¿Dónde consulto los trámites de titulación del ITT?', '¿Dónde está la bolsa de trabajo del ITT?', '¿Qué información hay sobre seguimiento de egresados del ITT?'],
    'Docentes / Personal': ['¿Dónde consulto el calendario escolar del ITT?', '¿Dónde está la normatividad del ITT?', '¿Qué servicios académicos digitales ofrece el ITT?'],
}
