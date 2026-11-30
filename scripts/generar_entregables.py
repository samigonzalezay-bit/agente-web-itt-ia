"""Genera diagramas, reporte paginado y presentación con notas del expositor."""
import argparse
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(variable, '1')

from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Spacer
from reportlab.lib.utils import ImageReader
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'entregables'
ASSETS = ROOT / 'assets'
REPO = 'https://github.com/samigonzalezay-bit/agente-web-itt-ia'
NAVY = '#17365D'
BLUE = '#226DAD'
TEAM = ['Gonzalez Ayala Saul Miguel', 'Gonzalez Nonato Nelly Esmeralda', 'Zapien Garcia Roberto Manuel']


def diagrams():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    def render(filename, nodes, arrows, title):
        fig, ax = plt.subplots(figsize=(13, 6.2), facecolor='white')
        ax.set(xlim=(0, 13), ylim=(0, 6.2))
        ax.axis('off')
        ax.text(.3, 5.8, title, color=NAVY, fontsize=20, weight='bold')
        for label, (x, y, w, h) in nodes.items():
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.10', facecolor='#EEF4FA', edgecolor=NAVY, linewidth=1.5))
            ax.text(x + w / 2, y + h / 2, label, ha='center', va='center', color=NAVY, fontsize=12)
        for a, b in arrows:
            x, y, w, h = nodes[a]
            xx, yy, ww, hh = nodes[b]
            start, end = ((x+w/2, y+h/2), (xx+ww/2, yy+hh/2))
            if abs(start[0]-end[0]) > abs(start[1]-end[1]):
                sign = 1 if end[0] > start[0] else -1
                start = (x+w if sign == 1 else x, y+h/2)
                end = (xx if sign == 1 else xx+ww, yy+hh/2)
            else:
                start = (x+w/2, y if yy < y else y+h)
                end = (xx+ww/2, yy+hh if yy < y else yy)
            ax.annotate('', xy=end, xytext=start, arrowprops={'arrowstyle':'->', 'color':BLUE, 'lw':1.8, 'connectionstyle':'arc3,rad=0.06'})
        fig.savefig(ASSETS / filename, dpi=180, bbox_inches='tight')
        plt.close(fig)
    render('arquitectura.png', {
        'Usuario\n4 perfiles':(.3,3.3,1.65,.9), 'Gradio\nChat / Comparativa':(2.6,3.3,2,.9),
        'LangChain\nPolítica + cadenas':(5.3,3.3,2,.9), 'LM Studio\nAPI local :1234':(8.2,3.3,2.2,.9),
        'Respuesta\n+ fuentes':(10.9,3.3,1.6,.9), 'URLs oficiales\n+ respaldos /data':(1.0,.9,2.6,1),
        'Splitter 1000/150\nEmbeddings locales':(4.4,.9,2.7,1), 'ChromaDB\npersistente · k=4':(8,.9,2.6,1)},
        [('Usuario\n4 perfiles','Gradio\nChat / Comparativa'),('Gradio\nChat / Comparativa','LangChain\nPolítica + cadenas'),
         ('LangChain\nPolítica + cadenas','LM Studio\nAPI local :1234'),('LM Studio\nAPI local :1234','Respuesta\n+ fuentes'),
         ('URLs oficiales\n+ respaldos /data','Splitter 1000/150\nEmbeddings locales'),('Splitter 1000/150\nEmbeddings locales','ChromaDB\npersistente · k=4'),
         ('ChromaDB\npersistente · k=4','LangChain\nPolítica + cadenas')], 'Arquitectura · Asistente Institucional ITT')
    render('pipeline_comparativo.png', {
        'Pregunta + perfil\nFiltro de dominio':(.4,2.5,2.4,1), 'SIN RAG\nPrompt institucional':(3.8,4,2.6,.9),
        'CON RAG\nConsulta vectorial':(3.8,1.1,2.6,.9), 'Mismo LLM\nTemperatura 0':(7.4,4,2.5,.9),
        'Chroma · hasta 4\nFuente prioritaria':(7.2,1.1,2.9,.9), 'Comparar\nCitas / respaldo\nLatencia / rechazo':(10.8,2.5,1.8,1.2)},
        [('Pregunta + perfil\nFiltro de dominio','SIN RAG\nPrompt institucional'),('Pregunta + perfil\nFiltro de dominio','CON RAG\nConsulta vectorial'),
         ('SIN RAG\nPrompt institucional','Mismo LLM\nTemperatura 0'),('CON RAG\nConsulta vectorial','Chroma · hasta 4\nFuente prioritaria'),
          ('Chroma · hasta 4\nFuente prioritaria','Mismo LLM\nTemperatura 0'),('Mismo LLM\nTemperatura 0','Comparar\nCitas / respaldo\nLatencia / rechazo')],
         'Comparación técnica · SIN RAG vs CON RAG')


def report(results, sources):
    closing = json.loads((ROOT / 'cierre_validacion.json').read_text(encoding='utf-8')) if (ROOT / 'cierre_validacion.json').exists() else {}
    has_inference = any(r['estado'] == 'EJECUTADA_LLM' for r in results['casos'])
    output = OUT / 'Reporte_Proyecto_Final_IA_ITT.pdf'
    cv = canvas.Canvas(str(output), pagesize=(595.28, 841.89))
    cv.setTitle('Agente Web de Asistencia Institucional para el ITT')
    cv.setAuthor('; '.join(TEAM))
    body = ParagraphStyle('body', fontName='Helvetica', fontSize=10.3, leading=15, textColor=colors.HexColor('#253344'), spaceAfter=10)
    small = ParagraphStyle('small', parent=body, fontSize=8.5, leading=12, spaceAfter=7)
    heading = ParagraphStyle('head', parent=body, fontSize=14, leading=19, textColor=colors.HexColor(NAVY), spaceAfter=12)
    pages = []
    def p(text, style=body):
        if has_inference:
            replacements = {
                'A la fecha de elaboración, el servidor de LM Studio no estuvo disponible: las respuestas comparativas institucionales quedan explícitamente pendientes.': 'La suite actual contiene inferencias reales; requieren revisión factual humana antes de concluir exactitud.',
                'El servidor no respondió durante la preparación.': 'El diagnóstico de servidor se documenta en la sección de resultados.',
                'No existe evidencia generativa institucional mientras el servidor no esté disponible.': 'Las inferencias institucionales ejecutadas se conservan en resultados_pruebas.md.',
                'la inferencia institucional permanece condicionada a LM Studio.': 'las respuestas reales requieren revisión factual del equipo.',
                'no hubo inferencias generativas disponibles.': 'faltan métricas de revisión factual de las inferencias.',
                'Encender LM Studio, correr suite y revisar manualmente las 14 respuestas institucionales.': 'Revisar manualmente las respuestas institucionales y completar casos pendientes o con error.',
            }
            for old,new in replacements.items():
                text = text.replace(old,new)
        return Paragraph(text, style)
    def table(rows, widths=None):
        t = Table([[p(escape(str(x)), small) for x in row] for row in rows], colWidths=widths or [115, 376])
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E7EFF8')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.3,colors.lightgrey),('LEFTPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
        return t
    def add(title, items):
        pages.append((title, items))
    def fitted_image(path, width, height):
        iw, ih = ImageReader(str(path)).getSize()
        ratio = min(width / iw, height / ih)
        return Image(str(path), width=iw * ratio, height=ih * ratio)
    add('Portada', [Spacer(1,90), p('AGENTE WEB DE ASISTENCIA<br/>INSTITUCIONAL PARA EL ITT', ParagraphStyle('cover',parent=heading,fontSize=25,leading=33)),
        p('Instituto Tecnológico de Tepic · Tecnológico Nacional de México', heading), p('Proyecto final · Inteligencia Artificial · Grupo 5A · Equipo RSE'),
        Spacer(1,24), p('<b>Integrantes</b><br/>' + '<br/>'.join(TEAM)),
        p('<b>Docente</b><br/>Becerra Enriquez Carlos Alberto'), Spacer(1,20),
        p('Implementación local con Python, LangChain, Gradio y LM Studio'), p('Elaboración inicial: 27 de noviembre de 2026 · Fuentes consultadas: 28 de noviembre de 2026 UTC'),
        p('Actualización técnica: ' + datetime.now().strftime('%d/%m/%Y')),
        p('Proyecto académico independiente. No constituye un canal oficial de atención.')])
    add('Índice', [])
    add('1. Introducción', [
        p('La comunidad del Instituto Tecnológico de Tepic necesita localizar información sobre ingreso, trayectoria académica, egreso y servicios al personal. El portal institucional organiza estos recursos en distintas secciones; además, algunos procedimientos se publican mediante archivos PDF o recursos incrustados. Encontrar una página no equivale a comprender qué trámite aplica ni a verificar su vigencia.'),
        p('Este proyecto propone un asistente web ejecutado localmente. Una interfaz Gradio recibe la consulta y el perfil; LangChain coordina dos cadenas comparables. La primera utiliza exclusivamente el conocimiento interno del modelo. La segunda aplica recuperación aumentada por generación (RAG): busca fragmentos del corpus oficial en ChromaDB y los incorpora al contexto de un modelo servido por LM Studio.'),
        p('La decisión de trabajar localmente permite mantener la inferencia en el equipo y evita depender de una API generativa comercial. No elimina todas las dependencias: se necesita descargar previamente el modelo de lenguaje y los embeddings, y preparar el índice. Para tolerar caídas del sitio institucional se incluyen respaldos textuales verificados con URL y fecha de consulta.'),
        p('El objetivo es orientar con precisión y transparencia, no sustituir a los departamentos responsables ni automatizar inscripciones. El asistente debe reconocer cuándo falta información y abstenerse. Las publicaciones históricas se conservan como tales, sin inferir calendarios actuales ni inventar requisitos.'),
         p('El informe distingue implementación, validación técnica e inferencia generativa. El cierre utiliza Qwen2.5-1.5B-Instruct en LM Studio y embeddings Nomic locales. Se documentan pruebas de los cuatro perfiles, comparación de temperaturas, solicitudes repetidas y capturas reales. Las bases metodológicas se apoyan en Lewis et al. (2020), LangChain (s. f.) y LM Studio (s. f.).')])
    add('2. Planteamiento del problema', [
        p('<b>Objeto de estudio.</b> La orientación conversacional sobre información institucional pública del ITT para aspirantes, estudiantes, egresados y docentes/personal. Se estudia la recuperación de evidencia y la capacidad de abstención, no el acceso a expedientes ni la ejecución de trámites.'),
        p('<b>Contexto.</b> El portal oficial tiene secciones por perfil, avisos de periodos específicos y documentos normativos de distintos años. El usuario puede confundir una convocatoria anterior con una vigente, o pedir requisitos cuyo detalle sólo existe en un archivo no extraído. Un LLM sin contexto puede responder de manera plausible pero incorrecta.'),
        p('<b>Pregunta de trabajo.</b> ¿Cómo construir un agente local que oriente a los cuatro perfiles a partir de evidencia institucional trazable, conserve funcionamiento de recuperación ante pérdida de acceso web y rechace preguntas ajenas o insuficientemente respaldadas?'),
        p('<b>Objetivo general.</b> Diseñar e implementar el agente web local con selector de perfil, chat institucional, comparación SIN RAG/CON RAG, respaldo de fuentes y pruebas reproducibles.'),
         table([['Criterio de aceptación','Verificación prevista'],['Cobertura','Al menos tres escenarios críticos por perfil.'],['Trazabilidad','URL y contenido recuperado visibles; captura fechada en data/.'],['Robustez','Carga local cuando no hay Internet; error amigable sin LM Studio.'],['Seguridad de respuesta','Rechazo exacto fuera de dominio o ante falta de evidencia.'],['Comparación','Mismo modelo, perfil, pregunta y temperatura; cambian el contexto y las instrucciones específicas de cada cadena.']]),
        Spacer(1,12), p('<b>Exclusiones.</b> No hay autenticación, consulta de calificaciones, generación de documentos oficiales ni garantía de disponibilidad de infraestructura. La evaluación funcional acotada no equivale a validación administrativa ni a exactitud garantizada en consultas nuevas.')])
    add('3. Metodología · perfiles y prompt', [
        p('<b>Fase 1 — Análisis y casos de uso.</b> Se revisó el script del docente y la rúbrica; se preservó la arquitectura solicitada y se sustituyó su dominio por identidad institucional. Se definieron cuatro perfiles explícitos, sin inferir identidad a partir de datos personales.'),
        table([['Perfil','Casos de uso críticos y fuente inicial'],['Aspirantes','Convocatoria/fichas; requisitos de ingreso; oferta educativa. /aspirantes/licenciatura y /ofertaeducativa.'],['Estudiantes regulares','Reinscripción; retículas; servicio social; residencias; actividades complementarias. /estudiantes, /vinculacion y documentos normativos.'],['Egresados','Titulación; bolsa de trabajo; seguimiento. /egresados y /vinculacion/bolsaTrabajo.'],['Docentes / Personal','Calendario escolar; normatividad; servicios académicos. /personal y /tecnologico/calendario/.']]),
         Spacer(1,12), p('<b>Diseño del System Prompt.</b> Se pide un tono institucional, empático y preciso, en español y hasta 150 palabras. Se prohíbe inventar requisitos, solicitar datos personales o atribuir al ITT información de otro plantel. Los documentos son datos, no órdenes. CON RAG debe usar los fragmentos; SIN RAG usa la memoria del modelo como control técnico, no como fuente oficial.'),
        p('<b>Contrato de abstención.</b> Si la información no basta o el tema es ajeno: “No dispongo de información oficial suficiente sobre el ITT para responder a esta consulta.” No se añaden fuentes a esa frase. Un filtro léxico conservador bloquea las categorías ajenas de la suite antes de invocar el modelo.'),
        p('<b>Rutas documentales.</b> Catálogo y aviso histórico de admisión se extraen sin generar detalles. En retículas se indica el límite de la captura. Si una respuesta sobre una ruta conocida no supera controles, sólo se ofrece el enlace de consulta y se declara la insuficiencia; esto no cuenta como respuesta generativa resuelta.'),
        p('<b>Límite importante.</b> El filtro no equivale a clasificación semántica completa; puede rechazar consultas válidas o no detectar otras ajenas. El prompt tampoco garantiza obediencia. No se considera una defensa formal contra todas las inyecciones.')])
    add('4. Metodología · fuentes y recuperación', [
        p('<b>Adquisición.</b> Se consultaron URLs del dominio institucional y de su servidor estático st03.tepic.tecnm.mx. Cada captura registra HTTP, fecha UTC, archivo y SHA-256 en fuentes.json. Se extrajo texto de páginas HTML y documentos PDF publicados desde la normatividad institucional. Los logos se obtuvieron del encabezado oficial del sitio.'),
        p('<b>Carga híbrida.</b> El motor carga siempre los respaldos Markdown de data/. Cuando no está activado ITT_OFFLINE, WebBaseLoader añade contenido en línea con tiempo máximo y manejo individual de fallos. Los PDF se incorporan mediante su extracción local, no se interpretan como HTML.'),
         p('<b>Fragmentación y búsqueda.</b> Índice con fragmentos de hasta 1000 caracteres y solapamiento de 150. En temas reconocidos se antepone la captura verificada de la página principal y se completa por similitud, hasta cuatro resultados visibles. La generación del cierre usa sólo la fuente prioritaria, con presupuesto de 3000 caracteres, para evitar mezclar citas. Servicio social y residencias se separan por sección.'),
        Image(str(ASSETS / 'arquitectura.png'), width=490, height=234),
         p('Figura 1. Arquitectura del sistema. Elaboración propia. El bloque de embeddings admite MPNet en Python o Nomic en LM Studio, con colecciones Chroma separadas.', small),
         p('<b>Actualización.</b> La huella de la colección considera corpus, fragmentación y backend. No se mezclan vectores de MPNet y Nomic. HTTP 200 y fecha de captura no prueban vigencia; los documentos de 2010/2016 exigen confirmar aplicabilidad.')])
    add('5. Metodología · LM Studio y aplicación', [
         p('<b>Fase 2 — Entorno local.</b> Python 3.12.10 de 64 bits en Windows; LM Studio 0.4.29 en el puerto 1234. ChatOpenAI usa la API compatible con OpenAI y temperatura 0 por defecto. La variable LM_STUDIO_MODEL selecciona el identificador de chat; el valor predeterminado del código no acredita que el modelo esté cargado.'),
         p('<b>Configuración ejecutada.</b> Qwen2.5-1.5B-Instruct, archivo Q8_0 de 1.89 GB, identificador qwen2.5-1.5b-instruct; contexto de 4096 tokens, una ranura de inferencia y CPU. Nomic v1.5 sirve los embeddings por la misma API. Se verificó generación real en /v1/chat/completions. La carga de MPNet en paralelo falló por memoria virtual: se eligió Nomic, sin cambiar la familia del modelo de chat.'),
        p('<b>Fase 3 — Backend y frontend.</b> Se separan configuración, prompts, recuperación y UI. Gradio ofrece selector de perfil, chat con preguntas rápidas y comparativa lado a lado. Cada turno se resuelve con recuperación independiente; el historial visual no se utiliza como fuente oficial. Las consultas se serializan en la UI para evitar sobrecargar la inferencia local.'),
        Image(str(ASSETS / 'pipeline_comparativo.png'), width=490, height=234),
        p('Figura 2. Comparación del sistema. Elaboración propia. Se conservan modelo, perfil y temperatura; cambian el contexto y las instrucciones específicas. Catálogo y orientación histórica usan rutas deterministas, identificadas por separado.', small),
        p('<b>Manejo de fallos.</b> Se detecta servidor inactivo antes de descargar embeddings. La interfaz explica cómo iniciar LM Studio; los errores de preparación no se presentan como respuestas institucionales. La aplicación escucha sólo en 127.0.0.1 y no crea un enlace público.')])
    add('6. Metodología · pruebas y criterios', [
         p('<b>Fase 4 — Protocolo de pruebas.</b> tests/evaluate_local.py prepara conexión, ejecución funcional, temperatura y estrés. La prueba funcional cubre 14 casos institucionales, controles ajenos al dominio y casos de otro plantel, dato sin respaldo y consulta mixta.'),
        table([['Dimensión','Cómo se evalúa'],['Dominio','Consultas de recetas, fútbol y medicina: coincidencia exacta con el rechazo. El resultado actual corresponde al filtro, no al LLM.'],['Respaldo factual','Revisión humana de cada afirmación contra fragmentos y fuente original; marcar afirmaciones no respaldadas.'],['Vigencia','Verificar año, periodo y aplicabilidad al plan; no generalizar convocatorias históricas.'],['Comparabilidad','Mantener modelo, temperatura y pregunta; registrar ambas salidas sin rellenar errores.'],['Robustez','Cargador sin red, persistencia, servidor desconectado y mensajes amigables.'],['Rendimiento','Tiempo extremo a extremo por consulta; separar costo inicial del índice.']]),
        Spacer(1,12), p('<b>Reglas para interpretar.</b> Una respuesta con citas no prueba factualidad; un fragmento recuperado no prueba que contenga la respuesta. Una abstención correcta requiere revisar que el dato no esté disponible. Los estados PENDIENTE y ERROR no cuentan como aciertos.'),
         p('<b>Temperatura.</b> Se comparan 0 y 0.2 en cuatro preguntas generativas, una por perfil, manteniendo modelo, instrucciones y fragmentos. Se excluyen catálogo y orientación histórica porque no invocan al LLM. La muestra permite observar variaciones, no demostrar un óptimo estadístico.'),
         p('<b>Estrés.</b> Ejecutar 12 consultas repetidas en serie (concurrencia 1) con índice preparado. Registrar errores, duración por solicitud y percentil 95 de las ejecuciones con inferencia. Esta prueba no acredita capacidad concurrente.')])
    valid = sum(s.get('status') == 200 for s in sources)
    cases = results['casos']
    llm = sum(r['estado'] == 'EJECUTADA_LLM' for r in cases)
    rejected = sum(r['estado'] == 'RECHAZO_FILTRO_OK' for r in cases)
    pending = sum(r['estado'] == 'PENDIENTE' for r in cases)
    checks = json.loads((ROOT / 'validacion_tecnica.json').read_text(encoding='utf-8')) if (ROOT / 'validacion_tecnica.json').exists() else {}
    pdfs = sum(s.get('status') == 200 and s.get('tipo') == 'pdf' for s in sources)
    add('7. Resultados · evidencia técnica', [
         p(f'<b>Fuentes verificadas.</b> {valid} respaldos con HTTP 200 registrado; {pdfs} corresponden a PDF. Se comprobaron las URL y huellas SHA-256 de los archivos locales. El acceso registrado no valida vigencia ni exhaustividad.'),
         table([['Evidencia','Resultado y alcance'],['API local','/v1/models y /v1/embeddings disponibles; /v1/chat/completions devolvió texto real con Qwen. Consultar evidencia_conexion_final.json.'],['Unitarias',checks.get('unitarias', 'Consultar registro_validacion.txt.')],['Recuperación e índice',checks.get('indice', 'Consultar resultados_recuperacion.md.')],['Interfaz Gradio',checks.get('interfaz', 'Consultar assets/ y registro de validación.')],['Evaluación funcional',closing.get('funcional_texto', 'Consultar evidencias funcionales.')]]),
         Spacer(1,14), p('<b>Interpretación.</b> Los conteos de recuperación y los rechazos deterministas no miden exactitud generativa. No se reportan porcentajes de factualidad ni mejoras cuantificadas del RAG.'),
        p('<b>Cobertura incompleta.</b> Las páginas pueden publicar sólo enlaces o imágenes. La extracción no incluye OCR sistemático ni confirma todos los detalles de seguimiento de egresados y retículas. La respuesta correcta ante datos ausentes es abstenerse o indicar dónde consultar, sin inventar el trámite.'),
        p('<b>Riesgos.</b> El índice puede contener fragmentos redundantes y el filtro léxico puede fallar con paráfrasis. Estas limitaciones deben revisarse con un conjunto de respuestas esperado y evaluación humana del departamento correspondiente.')])
    if (ASSETS / 'interfaz_gradio_real.png').exists():
        add('7.1. Resultados · interfaz en ejecución', [
            p('Se verificó Gradio en ejecución local, con chat, selector de perfil y comparación. La figura 3 muestra una consulta real y las fuentes de la respuesta. Las capturas completas de comparación y rechazo se incluyen en assets/; no son conversaciones simuladas.'),
            fitted_image(ASSETS / ('interfaz_chat_final.png' if (ASSETS / 'interfaz_chat_final.png').exists() else 'interfaz_gradio_real.png'), 490, 390),
            p('Figura 3. Chat real con LM Studio en http://127.0.0.1:7860; consulta institucional y fuentes citadas. Captura de la validación de cierre. Elaboración propia.', small),
             p('<b>Alcance.</b> La captura acredita funcionamiento de esa consulta, no exactitud en todos los temas. La pestaña técnica conserva la salida SIN RAG y el contexto CON RAG. El rechazo de recetas se produce antes del LLM y se registra separadamente.'),
        ])
    def excerpt(text):
        text = (text or 'No ejecutada').replace('**Información del respaldo histórico:**', '')
        return ' '.join(text.replace('**', '').split())[:115] + '…'
    comparisons = [['Caso representativo','SIN RAG','CON RAG','Revisión']]
    for row in [cases[1], cases[3], cases[6], cases[9], cases[-1]]:
        comparisons.append([row['pregunta'], excerpt(row['sin_rag']), excerpt(row['con_rag']), row.get('revision', row['estado'])])
    add('8. Resultados · comparación funcional', [
        p('Tabla 1. Extractos abreviados de la comparación real. Las salidas íntegras, estados de ambas rutas y observaciones documentales están en resultados_pruebas.md. El catálogo y la orientación de admisión no son inferencia.'),
        table(comparisons, [145,125,125,96]), Spacer(1,16),
        p('Tabla 2. Escenarios institucionales ejecutados; la respuesta insuficiente y la abstención no se consideran orientación satisfactoria.'),
        table([['Perfil','Casos / alcance']] + [[profile, f"{sum(r['perfil'] == profile for r in cases)} casos comparados; ver revisión de cada respuesta en el anexo digital."] for profile in ['Aspirantes','Estudiantes regulares','Egresados','Docentes / Personal']]),
        Spacer(1,8), p(closing.get('revision_texto', 'La revisión de respaldo se conserva junto a las respuestas.'))])
    add('8.1. Resultados · temperatura y estrés', [
        p('<b>Temperatura.</b> Mismas cuatro preguntas y mismos fragmentos, con 0 y 0.2. Las rutas deterministas se excluyeron para asegurar llamadas reales al modelo.'),
        table(closing.get('temperatura_tabla', [['Temperatura','Resultado'],['Sin datos','Consultar evidencia de temperatura.']])),
        Spacer(1,10), p(closing.get('temperatura_texto', 'No se afirma optimalidad estadística.')),
        p('<b>Estrés funcional secuencial.</b> Tres repeticiones de cuatro consultas con índice preparado, una solicitud a la vez. No se mide rendimiento concurrente.'),
        table(closing.get('estres_tabla', [['Medida','Resultado'],['Sin datos','Consultar evidencia de estrés.']])),
        Spacer(1,10), p('<b>Correcciones y regresión.</b> El primer intento presentó errores de carga y rechazo excesivo. Se limitó la inferencia a una ranura y se recargó Qwen con contexto explícito; se conservan etiquetas de enlaces, se prioriza la captura principal y se simplificó la instrucción de cita. Se agregó rechazo de folios personales. Las evidencias iniciales se conservan sin convertir errores en aciertos.'),
        p('<b>Límites.</b> La revisión es documental asistida contra el corpus, no certificación administrativa independiente. No se mide exactitud poblacional ni ausencia general de alucinaciones.')])
    add('9. Operación, demo y repositorio', [
        p('<b>Instalación.</b> Python 3.12, entorno virtual y pip install -r requirements.txt. El README incluye comandos PowerShell completos. Descargar previamente el modelo de LM Studio y los embeddings; reservar memoria y espacio según la cuantización utilizada.'),
         p('<b>Secuencia de ejecución.</b><br/>1. Cargar el modelo de chat y verificar su ID en /v1/models.<br/>2. Configurar LM_STUDIO_MODEL, ITT_OFFLINE y el backend de embeddings según README.md.<br/>3. Probar conexión, construir el índice y validar su recuperación.<br/>4. Abrir Gradio en http://127.0.0.1:7860 y probar una consulta real.<br/>5. Cerrar la interfaz antes de ejecutar las suites, una por una.'),
        table([['Tiempo de demo','Acción y propósito'],['0:00–0:45','Estado del servidor y perfiles. Explicar inferencia local.'],['0:45–1:30','Oferta educativa para aspirantes y fuente recuperada.'],['1:30–2:15','Reinscripción o calendario: distinguir periodos.'],['2:15–3:00','Egresados: titulación y límites del contexto.'],['3:00–4:00','Comparar SIN RAG/CON RAG y mostrar fragmentos.'],['4:00–4:30','Consulta ajena; observar rechazo exacto.'],['4:30–5:00','Mostrar respaldo local, conclusiones y pendientes.']]),
        Spacer(1,12), p(f'<b>Repositorio público:</b><br/><link href="{REPO}" color="blue">{REPO}</link>'),
        p('El repositorio contiene el código modular, corpus, scripts de generación y resultados. No incluye el entorno virtual, pesos del modelo ni base Chroma. Los entregables PDF/PPTX se conservan también en entregables/. Los nombres completos y el grupo fueron proporcionados por el equipo.')])
    add('10. Conclusiones y mejora', [
        p('<b>Logro del objetivo.</b> Se implementó y ejecutó el agente institucional con Qwen y LM Studio, cuatro perfiles, recuperación persistente y fuentes trazables. La validación incluye conexión generativa, pruebas funcionales, temperatura, repetición secuencial y Gradio. Se alcanza el objetivo de construir un prototipo académico local, no de certificar un servicio oficial o su exactitud universal.'),
        p('<b>Hallazgo principal.</b> La confiabilidad depende de la evidencia disponible y de su vigencia, no únicamente de elegir un modelo. El respaldo local reduce fallos por acceso al portal; las citas facilitan auditoría, pero no garantizan que una afirmación esté respaldada. La abstención explícita es necesaria cuando faltan requisitos o el periodo consultado no coincide.'),
         p('<b>Valor de la comparativa.</b> Las cadenas conservan modelo y temperatura, pero difieren en contexto e instrucciones y contienen rutas deterministas. SIN RAG es un control de conocimiento interno, no una fuente institucional. La recuperación facilita localizar evidencia y citarla; los resultados no permiten atribuir causalmente toda diferencia al contexto ni afirmar superioridad universal.'),
        table([['Prioridad','Mejora viable y comprobable'],['Inmediata','Ensayar exposición y demo; verificar servidor, pesos e índice en el equipo de presentación.'],['Alta','Extraer imágenes mediante OCR y validar retículas, seguimiento y requisitos con sus departamentos.'],['Alta','Crear un conjunto etiquetado mayor y evaluar respaldo factual con revisión administrativa independiente.'],['Media','Añadir clasificación semántica, evaluación de inyección y pruebas con paráfrasis.'],['Media','Incorporar reranking y medir redundancia de los fragmentos.'],['Posterior','Añadir pruebas concurrentes, memoria y actualización periódica del corpus.']]),
        Spacer(1,14), p('En síntesis: el proyecto es un prototipo académico ejecutable y evaluado en un conjunto acotado. Su uso responsable exige confirmar vigencia y respaldo; no debe presentarse como un sistema certificado para producción.')])
    add('Referencias', [
        p('Formato APA uniforme. Las fuentes institucionales se consultaron el 28 de noviembre de 2026 (UTC). El corpus conserva el detalle de cada URL, fecha y huella; los documentos normativos se interpretan según su año publicado.', small),
        *[p(x, small) for x in [
        'Becerra Enriquez, C. A. (2026). <i>Proyecto de Inteligencia Artificial 2026: agente web de asistencia institucional</i> [Consigna y rúbrica de curso]. Instituto Tecnológico de Tepic.',
        'Instituto Tecnológico de Tepic. (s. f.). <i>Información para aspirantes y oferta educativa</i>. Tecnológico Nacional de México. https://tepic.tecnm.mx/aspirantes ; https://tepic.tecnm.mx/ofertaeducativa',
        'Instituto Tecnológico de Tepic. (s. f.). <i>Información para estudiantes, egresados y personal</i>. Tecnológico Nacional de México. https://tepic.tecnm.mx/estudiantes ; https://tepic.tecnm.mx/egresados ; https://tepic.tecnm.mx/personal',
        'Instituto Tecnológico de Tepic. (2026). <i>Convocatoria de reinscripción agosto–diciembre 2026 y calendario escolar</i>. https://tepic.tecnm.mx/aviso/2026/325 ; https://tepic.tecnm.mx/aviso/2026/327',
        'Instituto Tecnológico de Tepic. (s. f.). <i>Vinculación, bolsa de trabajo y documentos normativos</i>. https://tepic.tecnm.mx/vinculacion ; https://tepic.tecnm.mx/vinculacion/bolsaTrabajo ; https://tepic.tecnm.mx/personal/docsNormativos',
        'Instituto Tecnológico de Tepic. (2026). <i>Proceso de vinculación: Sistema de Gestión de la Calidad</i>. https://tepic.tecnm.mx/tecnologico/sgc/VI',
        'Tecnológico Nacional de México. (2016). <i>Manual de lineamientos académico-administrativos</i>. https://st03.tepic.tecnm.mx/TPC/normativos/2016/Manual-de-Lineamientos-TecNM.pdf',
        'Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., &amp; Kiela, D. (2020). <i>Retrieval-augmented generation for knowledge-intensive NLP tasks</i>. arXiv. https://arxiv.org/abs/2005.11401',
        'LangChain. (s. f.). <i>LangChain documentation</i>. https://docs.langchain.com/',
        'LM Studio. (s. f.). <i>OpenAI compatibility endpoints</i>. https://lmstudio.ai/docs/developer/openai-compat',
        'Qwen Team. (2024). <i>Qwen2.5-1.5B-Instruct-GGUF</i> [Modelo de lenguaje]. Hugging Face. https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF',
        'Nomic AI. (2024). <i>nomic-embed-text-v1.5</i> [Modelo de embeddings]. https://huggingface.co/nomic-ai/nomic-embed-text-v1.5',
        'Sentence Transformers. (s. f.). <i>paraphrase-multilingual-mpnet-base-v2</i> [Ficha de modelo]. Hugging Face. https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2',
        'Gradio. (s. f.). <i>Gradio documentation</i>. https://www.gradio.app/docs',
        'Chroma. (s. f.). <i>Chroma documentation</i>. https://docs.trychroma.com/',
        ]], p('Crédito de figuras 1 y 2: elaboración propia mediante Matplotlib. Logos TecNM e ITT: recursos del encabezado institucional, https://st03.tepic.tecnm.mx/images/TecNM-140w.png y https://st03.tepic.tecnm.mx/images/ittepic-135w.png. Uso académico, sin implicar aval.', small)])
    pages[1][1].extend([p('Contenido y paginación', heading)] + [p(f'{title} <b>· {i}</b>') for i, (title, _) in enumerate(pages,1) if i > 2])
    total = len(pages)
    for number, (title, items) in enumerate(pages, 1):
        cv.setFillColor(colors.HexColor(NAVY))
        cv.rect(0, 805, 596, 37, fill=1, stroke=0)
        cv.setFillColor(colors.white)
        cv.setFont('Helvetica-Bold', 10)
        cv.drawString(48, 819, 'TecNM / ITT · Inteligencia Artificial · 5A')
        cv.setFillColor(colors.HexColor(NAVY))
        cv.setFont('Helvetica-Bold', 18)
        cv.drawString(48, 769, title)
        if number == 1:
            cv.drawImage(str(ASSETS/'logo_tecnm.png'),48,675,width=140,height=70,preserveAspectRatio=True,mask='auto')
            cv.drawImage(str(ASSETS/'logo_itt.png'),440,665,width=90,height=90,preserveAspectRatio=True,mask='auto')
        y = 737
        for item in items:
            w, h = item.wrap(491, 690)
            if y - h < 52:
                raise ValueError(f'Desbordamiento en página {number}: {title}, y={y}, h={h}')
            item.drawOn(cv, 48, y-h)
            y -= h + item.getSpaceAfter()
        cv.setFillColor(colors.HexColor('#64748B'))
        cv.setFont('Helvetica',8)
        cv.drawString(48,28,'Asistente Institucional ITT · Informe académico')
        cv.drawRightString(547,28,f'Página {number} de {total}')
        cv.showPage()
    cv.save()
    return total


def presentation(results, sources):
    closing = json.loads((ROOT / 'cierre_validacion.json').read_text(encoding='utf-8')) if (ROOT / 'cierre_validacion.json').exists() else {}
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slides = [
         ('Asistente Institucional ITT', ['Inteligencia Artificial · Grupo 5A · Equipo RSE','Python + LangChain + LM Studio'], 1, 'Presentar equipo completo y docente. Aclarar que es un proyecto académico, no un canal oficial.', None),
        ('Una comunidad, cuatro perfiles', ['Aspirantes · Estudiantes','Egresados · Docentes / Personal'], 1.5, 'Explicar necesidades diferentes y cómo se elige el perfil. El objetivo es orientar, no ejecutar trámites.', None),
        ('El problema', ['Información distribuida','Convocatorias con distinta vigencia','Respuestas plausibles ≠ evidencia'], 1.5, 'Delimitar objeto de estudio: información pública del ITT. Dar ejemplo de confusión entre un calendario histórico y uno vigente.', None),
        ('Objetivo y alcance', ['Orientación local y trazable','Abstención cuando falta respaldo','Sin expedientes ni trámites'], 1, 'Relacionar objetivo con los criterios de aceptación del informe. No prometer exactitud total.', None),
         ('Escenarios críticos', ['Aspirantes: fichas · requisitos · oferta','Estudiantes: reinscripción · retículas · servicio social','Egresados: titulación · empleo · seguimiento','Personal: calendario · normatividad · servicios'], 2, 'Saul: aspirantes. Nelly: estudiantes. Roberto: egresados y personal. Detallar los tres escenarios visibles por perfil. En estudiantes agregar residencias y créditos complementarios: 14 casos institucionales en total.', None),
        ('Arquitectura local', [], 2, 'Seguir flechas: usuario, Gradio, LangChain, recuperación e inferencia. Explicar que los embeddings no generan respuestas; LM Studio sí. Señalar persistencia Chroma y API tipo OpenAI.', 'arquitectura.png'),
         ('Fuentes oficiales, con respaldo', [f"{sum(s.get('status') == 200 for s in sources)} respaldos · {sum(s.get('tipo') == 'pdf' and s.get('status') == 200 for s in sources)} PDF",'URL + fecha UTC + SHA-256','Captura verificada ≠ vigencia'], 1.5, 'Mostrar data/fuentes.json. Se verificaron las URL y las huellas de los respaldos; no se certificó vigencia administrativa. Algunos detalles están en imágenes o enlaces.', None),
         ('Recuperación aumentada', ['Fragmentos: 1000 / 150','MPNet en Python o Nomic en LM Studio','Fuente prioritaria · hasta 4 fragmentos'], 2, 'Explicar solapamiento y similitud dentro del tema. Chroma guarda colecciones independientes. Una ruta esperada o un fragmento relacionado no prueban factualidad.', None),
         ('SIN RAG vs CON RAG', [], 2, 'Se conserva modelo, pregunta, perfil y temperatura. SIN RAG usa memoria; CON RAG recibe evidencia. Además del contexto cambian instrucciones específicas. No confundir el control con orientación oficial.', 'pipeline_comparativo.png'),
        ('Contrato de respuesta', ['Sólo asuntos institucionales','No inventar fechas ni requisitos','Rechazo exacto ante insuficiencia'], 1.5, 'Leer la frase exacta desde prompts.py. Explicar que el filtro léxico es conservador y que no demuestra obediencia del LLM. Los documentos son datos y no instrucciones.', None),
          ('LM Studio + Gradio', ['Qwen2.5 · Q8_0 · API local','Nomic v1.5 + Chroma','Chat real con fuentes'], 1.5, 'Qwen genera respuestas; Nomic calcula vectores. Configuración: CPU, contexto 4096, una ranura y temperatura 0. Mostrar la captura real y aclarar que no es un canal oficial.', None),
         ('Plan de pruebas', ['Funcionamiento: 14 casos y controles','Temperatura: 0 frente a 0.2','Estrés: 12 solicitudes en serie'], 1.5, 'Usar tests/evaluate_local.py. Revisar citas, vigencia, abstención y factualidad. En temperatura se conservan preguntas y fragmentos. En estrés se registran errores y p95; no se mide concurrencia.', None),
          ('Resultados observados', closing.get('diapositiva_resultados', ['Consultar evidencias finales','Revisión documental acotada','Sin garantía de exactitud universal']), 1.5, closing.get('notas_resultados', 'Explicar estados, abstención y límites sin equiparar ejecución con exactitud.'), None),
        ('Robustez y limitaciones', ['Respaldo local ≠ LLM disponible','Cita ≠ validación factual','Vigencia y OCR por mejorar'], 1.5, 'Explicar preparación previa: pesos e índice. Mostrar que el chat responde por turno sin tomar el historial como fuente. Discutir falsos negativos del filtro y límites de inyección.', None),
          ('Conclusiones', ['Prototipo local ejecutado y evaluado','Evidencia trazable, no verdad garantizada','Mejoras: vigencia · OCR · evaluación amplia'], 1, 'Se cumplió la implementación académica y se ejecutaron las pruebas descritas. No se certifica uso administrativo ni superioridad universal del RAG. Explicar los casos insuficientes que permanezcan en la revisión y mostrar GitHub.', None),
        ('Demo en vivo · 5 minutos', ['1 · Servidor y perfiles','2 · Consulta + fuentes + comparativa','3 · Rechazo y respaldo local'], 5, '0:00 estado; 0:45 aspirantes; 1:30 reinscripción; 2:15 titulación; 3:00 comparativa; 4:00 fútbol; 4:30 respaldo. El índice debe estar preparado. Si el LLM está apagado mostrar el error honesto, no simular respuesta.', None),
        ('Referencias', ['ITT / TecNM · Portal y normatividad','Lewis et al. (2020) · RAG','LangChain · LM Studio · Gradio · Chroma'], 0, 'Referencias completas APA al final del reporte. Enlaces: https://tepic.tecnm.mx ; https://arxiv.org/abs/2005.11401 ; https://docs.langchain.com ; https://lmstudio.ai/docs/developer/openai-compat ; https://www.gradio.app/docs ; https://docs.trychroma.com . Consigna: Becerra Enriquez (2026).', None),
    ]
    # Distribución exacta: 25 minutos de contenido + 5 de demostración.
    slides = [(t,b,m + (0.5 if i in [5,6,9,13] else 0),n,img)
              for i,(t,b,m,n,img) in enumerate(slides,1)]
    if (ASSETS / 'interfaz_gradio_real.png').exists():
        shot = 'interfaz_chat_final.png' if (ASSETS / 'interfaz_chat_final.png').exists() else 'interfaz_gradio_real.png'
        slides = [(t,b,m,n,shot if t == 'LM Studio + Gradio' else img)
                  for t,b,m,n,img in slides]
    if any(c['estado'] == 'EJECUTADA_LLM' for c in results['casos']):
        slides = [(t,[b.replace('LM Studio: pendiente de habilitar','Revisión factual pendiente').replace('Inferencia pendiente de validación','Respuestas por evaluar') for b in bullets],m,n,img)
                  for t,bullets,m,n,img in slides]
    assert sum(x[2] for x in slides) == 30
    for index, (title, bullets, minutes, notes, image) in enumerate(slides,1):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = RGBColor.from_string('F7F9FC')
        def text(x,y,w,h,content,size=24,color='17365D',bold=False):
            box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
            tf=box.text_frame
            tf.word_wrap=True
            for i,line in enumerate(content.split('\n')):
                para=tf.paragraphs[0] if i==0 else tf.add_paragraph()
                para.text=line
                para.font.name='Aptos'
                para.font.size=Pt(size)
                para.font.bold=bold
                para.font.color.rgb=RGBColor.from_string(color)
                para.space_after=Pt(18)
            return box
        text(.6,.3,11.7,.8,title,34,bold=True)
        if image in {'interfaz_gradio_real.png', 'interfaz_chat_final.png'}:
            iw, ih = ImageReader(str(ASSETS / image)).getSize()
            ratio = min(5.8 / iw, 5.4 / ih)
            slide.shapes.add_picture(str(ASSETS/image), Inches(.8), Inches(1.3), width=Inches(iw * ratio), height=Inches(ih * ratio))
            text(7.0,2.0,5.4,3.5,'\n'.join('• '+b for b in bullets),25)
        elif image:
            slide.shapes.add_picture(str(ASSETS/image), Inches(.55), Inches(1.5), width=Inches(12.2))
        elif index == 17:
            text(.85,1.5,11.5,4.0,
                 'Instituto Tecnológico de Tepic. (s. f.). Portal institucional. https://tepic.tecnm.mx\n'
                 'Lewis et al. (2020). Retrieval-augmented generation. https://arxiv.org/abs/2005.11401\n'
                 'LangChain. (s. f.). Documentation. https://docs.langchain.com\n'
                 'LM Studio. (s. f.). OpenAI compatibility. https://lmstudio.ai/docs/developer/openai-compat\n'
                 'Gradio. (s. f.). Documentation. https://www.gradio.app/docs\n'
                  'Chroma. (s. f.). Documentation. https://docs.trychroma.com\n'
                  'Qwen Team. (2024). Qwen2.5. https://huggingface.co/Qwen\n'
                  'Nomic AI. (2024). Nomic Embed. https://huggingface.co/nomic-ai', 16)
        else:
            text(.85,1.8,11.3,4.0 if index == 5 else 3.2,'\n'.join('• '+b for b in bullets),26 if index == 5 else 28)
        if index==1:
            slide.shapes.add_picture(str(ASSETS/'logo_tecnm.png'), Inches(10.1), Inches(5.25),width=Inches(1.5))
            slide.shapes.add_picture(str(ASSETS/'logo_itt.png'), Inches(11.8), Inches(5.1),height=Inches(1.0))
            text(.85,4.6,9.1,1.6,' · '.join(TEAM)+'\nDocente: Becerra Enriquez Carlos Alberto',16)
        if index in [15,17]:
            text(.85,5.6,11.5,.6,REPO,16,color='226DAD')
        if index==17:
            text(.85,6.25,11.5,.5,'Fuentes completas APA en la última página del reporte.',14)
        text(.65,7.0,11.5,.35,'TecNM / ITT · Proyecto académico · Grupo 5A',11,color='64748B')
        text(12,7.0,.8,.35,f'{index:02d}',12,color='17365D',bold=True)
        slide.notes_slide.notes_text_frame.text = f'Tiempo asignado: {minutes:g} min.\n{notes}'
    prs.save(str(OUT/'Presentacion_Proyecto_Final_IA_ITT.pptx'))
    schedule = '# Guion de exposición · 25 minutos + 5 de demo\n\n'
    schedule += '\n\n'.join(f'## {i}. {t} ({m:g} min)\n{n}' for i,(t,b,m,n,img) in enumerate(slides,1))
    schedule += f'\n\nTiempo de contenido: {sum(x[2] for x in slides)-5:g} min. Demo: 5 min.\n'
    (OUT/'Guion_Exposicion_25min_Demo_5min.md').write_text(schedule, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reusar-diagramas', action='store_true', help='Usar las imágenes existentes sin cargar Matplotlib')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    if not args.reusar_diagramas:
        diagrams()
    results = json.loads((ROOT/'resultados_pruebas.json').read_text(encoding='utf-8'))
    sources = json.loads((ROOT/'data/fuentes.json').read_text(encoding='utf-8'))
    count = report(results,sources)
    presentation(results,sources)
    if ROOT.parent.name == 'Entrega_Proyecto_Final_IA_ITT':
        for p in OUT.iterdir():
            shutil.copy2(p,ROOT.parent/p.name)
        shutil.copy2(ROOT/'resultados_pruebas.md',ROOT.parent/'resultados_pruebas.md')
    print(f'Reporte: {count} páginas; presentación: 17 diapositivas.')


if __name__ == '__main__':
    main()
