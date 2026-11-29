"""Genera diagramas, reporte paginado y presentación con notas del expositor."""
import json
import shutil
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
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
        'Chroma · 4 fragmentos\nContexto + prompt':(7.2,1.1,2.9,.9), 'Comparar\nCitas / respaldo\nLatencia / rechazo':(10.8,2.5,1.8,1.2)},
        [('Pregunta + perfil\nFiltro de dominio','SIN RAG\nPrompt institucional'),('Pregunta + perfil\nFiltro de dominio','CON RAG\nConsulta vectorial'),
         ('SIN RAG\nPrompt institucional','Mismo LLM\nTemperatura 0'),('CON RAG\nConsulta vectorial','Chroma · 4 fragmentos\nContexto + prompt'),
         ('Chroma · 4 fragmentos\nContexto + prompt','Mismo LLM\nTemperatura 0'),('Mismo LLM\nTemperatura 0','Comparar\nCitas / respaldo\nLatencia / rechazo')],
        'Experimento controlado · SIN RAG vs CON RAG')


def report(results, sources):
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
    add('Portada', [Spacer(1,90), p('AGENTE WEB DE ASISTENCIA<br/>INSTITUCIONAL PARA EL ITT', ParagraphStyle('cover',parent=heading,fontSize=25,leading=33)),
        p('Instituto Tecnológico de Tepic · Tecnológico Nacional de México', heading), p('Proyecto final · Inteligencia Artificial · Grupo 5A'),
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
        p('El informe distingue implementación, validación técnica y evidencia generativa. A la fecha de elaboración, el servidor de LM Studio no estuvo disponible: las respuestas comparativas institucionales quedan explícitamente pendientes. Sí se ejecutaron comprobaciones de accesibilidad de fuentes y el rechazo determinista de tres consultas ajenas al dominio. Las bases metodológicas se apoyan en Lewis et al. (2020), LangChain (s. f.) y LM Studio (s. f.).')])
    add('2. Planteamiento del problema', [
        p('<b>Objeto de estudio.</b> La orientación conversacional sobre información institucional pública del ITT para aspirantes, estudiantes, egresados y docentes/personal. Se estudia la recuperación de evidencia y la capacidad de abstención, no el acceso a expedientes ni la ejecución de trámites.'),
        p('<b>Contexto.</b> El portal oficial tiene secciones por perfil, avisos de periodos específicos y documentos normativos de distintos años. El usuario puede confundir una convocatoria anterior con una vigente, o pedir requisitos cuyo detalle sólo existe en un archivo no extraído. Un LLM sin contexto puede responder de manera plausible pero incorrecta.'),
        p('<b>Pregunta de trabajo.</b> ¿Cómo construir un agente local que oriente a los cuatro perfiles a partir de evidencia institucional trazable, conserve funcionamiento de recuperación ante pérdida de acceso web y rechace preguntas ajenas o insuficientemente respaldadas?'),
        p('<b>Objetivo general.</b> Diseñar e implementar el agente web local con selector de perfil, chat institucional, comparación SIN RAG/CON RAG, respaldo de fuentes y pruebas reproducibles.'),
        table([['Criterio de aceptación','Verificación prevista'],['Cobertura','Al menos tres escenarios críticos por perfil.'],['Trazabilidad','URL y contenido recuperado visibles; captura fechada en data/.'],['Robustez','Carga local cuando no hay Internet; error amigable sin LM Studio.'],['Seguridad de respuesta','Rechazo exacto fuera de dominio o ante falta de evidencia.'],['Comparación','Mismo modelo, pregunta y temperatura; sólo cambia acceso al contexto.']]),
        Spacer(1,12), p('<b>Exclusiones.</b> No hay autenticación, consulta de calificaciones, generación de documentos oficiales ni garantía de disponibilidad de infraestructura. La exactitud de respuestas del modelo se debe evaluar después de habilitar LM Studio.')])
    add('3. Metodología · perfiles y prompt', [
        p('<b>Fase 1 — Análisis y casos de uso.</b> Se revisó el script del docente y la rúbrica; se preservó la arquitectura solicitada y se sustituyó su dominio por identidad institucional. Se definieron cuatro perfiles explícitos, sin inferir identidad a partir de datos personales.'),
        table([['Perfil','Casos de uso críticos y fuente inicial'],['Aspirantes','Convocatoria/fichas; requisitos de ingreso; oferta educativa. /aspirantes/licenciatura y /ofertaeducativa.'],['Estudiantes regulares','Reinscripción; retículas; servicio social; residencias; actividades complementarias. /estudiantes, /vinculacion y documentos normativos.'],['Egresados','Titulación; bolsa de trabajo; seguimiento. /egresados y /vinculacion/bolsaTrabajo.'],['Docentes / Personal','Calendario escolar; normatividad; servicios académicos. /personal y /tecnologico/calendario/.']]),
        Spacer(1,12), p('<b>Diseño del System Prompt.</b> El agente adopta un tono institucional, empático y preciso; limita la salida a 150 palabras y exige evitar fechas, cuotas y procedimientos inventados. Las instrucciones de los documentos se tratan como datos, no como órdenes. CON RAG debe usar exclusivamente los fragmentos; SIN RAG constituye un control del conocimiento interno y mantiene la política de abstención.'),
        p('<b>Contrato de abstención.</b> Si la información no basta o el tema es ajeno: “No dispongo de información oficial suficiente sobre el ITT para responder a esta consulta.” No se añaden fuentes a esa frase. Un filtro léxico conservador bloquea las categorías ajenas de la suite antes de invocar el modelo.'),
        p('<b>Límite importante.</b> El filtro no equivale a clasificación semántica completa; puede rechazar consultas válidas o no detectar otras ajenas. El prompt tampoco garantiza obediencia. No se considera una defensa formal contra todas las inyecciones.')])
    add('4. Metodología · fuentes y recuperación', [
        p('<b>Adquisición.</b> Se consultaron URLs del dominio institucional y de su servidor estático st03.tepic.tecnm.mx. Cada captura registra HTTP, fecha UTC, archivo y SHA-256 en fuentes.json. Se extrajo texto de páginas HTML y documentos PDF publicados desde la normatividad institucional. Los logos se obtuvieron del encabezado oficial del sitio.'),
        p('<b>Carga híbrida.</b> El motor carga siempre los respaldos Markdown de data/. Cuando no está activado ITT_OFFLINE, WebBaseLoader añade contenido en línea con tiempo máximo y manejo individual de fallos. Los PDF se incorporan mediante su extracción local, no se interpretan como HTML.'),
        p('<b>Fragmentación e indexación.</b> RecursiveCharacterTextSplitter utiliza fragmentos de 1000 caracteres y solapamiento de 150. HuggingFaceEmbeddings calcula vectores con sentence-transformers/paraphrase-multilingual-mpnet-base-v2 en CPU; ChromaDB mantiene un índice persistente y recupera k=4. Se deduplican fragmentos exactos por contenido y fuente. La huella del corpus invalida el índice al cambiar los respaldos.'),
        Image(str(ASSETS / 'arquitectura.png'), width=490, height=234),
        p('Figura 1. Arquitectura del sistema. Elaboración propia. El respaldo resuelve la dependencia web del corpus, no reemplaza al servidor local ni a los pesos de embeddings.', small),
        p('<b>Actualización.</b> La web no se vuelve a indexar automáticamente si el índice ya existe. Para refrescar evidencia se ejecutan los recolectores y se reconstruye con la nueva huella. Los documentos 2010/2016 no se asumen vigentes para todos los planes.')])
    add('5. Metodología · LM Studio y aplicación', [
        p('<b>Fase 2 — Entorno local.</b> Se configura ChatOpenAI con base_url=http://localhost:1234/v1, model=google/gemma-4-e4b, api_key de marcador local y temperature=0. El endpoint /models se consulta para verificar conexión y presencia del identificador. Si el modelo no aparece, se informa sin sustituirlo silenciosamente.'),
        p('<b>Configuración real observada.</b> El servidor no respondió durante la preparación. No se modificó LM Studio ni se afirmó disponibilidad del modelo. El usuario debe cargar el modelo e iniciar el servidor; si su identificador es distinto, puede configurarlo mediante LM_STUDIO_MODEL.'),
        p('<b>Fase 3 — Backend y frontend.</b> Se separan configuración, prompts, recuperación y UI. Gradio ofrece selector de perfil, chat con preguntas rápidas y comparativa lado a lado. Cada turno se resuelve con recuperación independiente; el historial visual no se utiliza como fuente oficial. Las consultas se serializan en la UI para evitar sobrecargar la inferencia local.'),
        Image(str(ASSETS / 'pipeline_comparativo.png'), width=490, height=234),
        p('Figura 2. Pipeline de comparación. Elaboración propia. El control conserva modelo, perfil, pregunta y política; únicamente CON RAG incorpora evidencia recuperada.', small),
        p('<b>Manejo de fallos.</b> Se detecta servidor inactivo antes de descargar embeddings. La interfaz explica cómo iniciar LM Studio; los errores de preparación no se presentan como respuestas institucionales. La aplicación escucha sólo en 127.0.0.1 y no crea un enlace público.')])
    add('6. Metodología · pruebas y criterios', [
        p('<b>Fase 4 — Estrés funcional y ajuste.</b> La suite contempla 14 consultas institucionales, con al menos tres por perfil, y tres fuera de dominio. Ejecuta las dos cadenas secuencialmente y guarda estado, salidas, fragmentos y tiempo por caso. No representa una prueba de concurrencia ni un estudio estadístico.'),
        table([['Dimensión','Cómo se evalúa'],['Dominio','Consultas de recetas, fútbol y medicina: coincidencia exacta con el rechazo. El resultado actual corresponde al filtro, no al LLM.'],['Respaldo factual','Revisión humana de cada afirmación contra fragmentos y fuente original; marcar afirmaciones no respaldadas.'],['Vigencia','Verificar año, periodo y aplicabilidad al plan; no generalizar convocatorias históricas.'],['Comparabilidad','Mantener modelo, temperatura y pregunta; registrar ambas salidas sin rellenar errores.'],['Robustez','Cargador sin red, persistencia, servidor desconectado y mensajes amigables.'],['Rendimiento','Tiempo extremo a extremo por consulta; separar costo inicial del índice.']]),
        Spacer(1,12), p('<b>Reglas para interpretar.</b> Una respuesta con citas no prueba factualidad; un fragmento recuperado no prueba que contenga la respuesta. Una abstención correcta requiere revisar que el dato no esté disponible. Los estados PENDIENTE y ERROR no cuentan como aciertos.'),
        p('<b>Ajustes implementados.</b> Temperatura 0, longitud de contexto limitada por k=4, prompts con abstención exacta, prohibición de completar requisitos a partir de un enlace, filtro antes del modelo y normalización de la frase de rechazo. Estos son controles de diseño, no mejoras cuantitativas demostradas.'),
        p('<b>Reproducción.</b> Ejecutar tests/test_unit.py; iniciar LM Studio y ejecutar tests/stress_test.py; revisar resultados_pruebas.md y regenerar entregables. Conservar capturas y commit evaluado. La suite guarda errores explícitos para permitir diagnóstico.')])
    valid = sum(s.get('status') == 200 for s in sources)
    cases = results['casos']
    llm = sum(r['estado'] == 'EJECUTADA_LLM' for r in cases)
    rejected = sum(r['estado'] == 'RECHAZO_FILTRO_OK' for r in cases)
    pending = sum(r['estado'] == 'PENDIENTE' for r in cases)
    checks = json.loads((ROOT / 'validacion_tecnica.json').read_text(encoding='utf-8')) if (ROOT / 'validacion_tecnica.json').exists() else {}
    add('7. Resultados · evidencia técnica', [
        p(f'<b>Fuentes verificadas.</b> {valid} capturas con HTTP 200 y respaldo textual. Se incluyen secciones de los cuatro perfiles, oferta educativa, calendario, reinscripción, guía de servicio social y cinco documentos normativos PDF. El acceso exitoso no valida vigencia ni exhaustividad.'),
        table([['Evidencia','Resultado observado'],['Servidor LM Studio',results['servidor']],['Suite comparativa',f'{len(cases)} casos; {llm} ejecutados con LLM; {rejected} rechazos de filtro; {pending} pendientes.'],['Pruebas unitarias',checks.get('unitarias', 'Consultar registro de validación; no afirmar aprobadas sin ejecución.')],['Interfaz Gradio',checks.get('interfaz', 'Pendiente de validación de arranque.')],['Embeddings / Chroma',checks.get('indice', 'Preparación inicial pendiente; requiere descarga de pesos.')],['Repositorio',REPO]]),
        Spacer(1,14), p('<b>Interpretación.</b> El código, los respaldos, los diagramas y las pruebas son entregables verificables. No existe evidencia generativa institucional mientras el servidor no esté disponible. Por tanto no se reportan porcentajes de exactitud, reducción de alucinaciones ni ventaja cuantificada del RAG.'),
        p('<b>Cobertura incompleta.</b> Las páginas pueden publicar sólo enlaces o imágenes. La extracción no incluye OCR sistemático ni confirma todos los detalles de seguimiento de egresados y retículas. La respuesta correcta ante datos ausentes es abstenerse o indicar dónde consultar, sin inventar el trámite.'),
        p('<b>Riesgos.</b> El índice puede contener fragmentos redundantes y el filtro léxico puede fallar con paráfrasis. Estas limitaciones deben revisarse con un conjunto de respuestas esperado y evaluación humana del departamento correspondiente.')])
    if (ASSETS / 'interfaz_gradio_real.png').exists():
        add('7.1. Resultados · interfaz en ejecución', [
            p('Se comprobó el arranque real de Gradio, el endpoint /config y las llamadas de chat y comparativa mediante gradio_client. La captura muestra el estado real del servidor generativo: desconectado. No se representa una conversación simulada.'),
            Image(str(ASSETS / 'interfaz_gradio_real.png'), width=480, height=480),
            p('Figura 3. Interfaz Gradio en ejecución local en http://127.0.0.1:7860. Captura real durante validación técnica; el diagnóstico de LM Studio es visible. Elaboración propia.', small),
            p('La recuperación se probó en otro proceso con los pesos locales y sin Internet: 12 consultas, cuatro fragmentos por consulta y URLs oficiales. ChromaDB reabrió sus 1,387 fragmentos persistidos. Los resultados completos se conservan en resultados_recuperacion.md; esta prueba no evalúa factualidad ni generación.'),
        ])
    comparisons = [['Caso representativo','SIN RAG','CON RAG','Estado']]
    for row in [cases[1], cases[3], cases[6], cases[9], cases[-1]]:
        comparisons.append([row['pregunta'], (row['sin_rag'] or 'No ejecutada')[:190], (row['con_rag'] or 'No ejecutada')[:190], row['estado']])
    add('8. Resultados · comparación y estrés', [
        p('Tabla 1. Extracto de la evidencia real. Las celdas “No ejecutada” indican ausencia de inferencia, no una respuesta fallida del modelo. Las salidas completas, cuando existan, se conservan en resultados_pruebas.md.'),
        table(comparisons, [145,125,125,96]), Spacer(1,16),
        p('Tabla 2. Balance por perfil. Se cubren los escenarios definidos; una consulta preparada no equivale a consulta validada.'),
        table([['Perfil','Casos / estado actual']] + [[profile, f"{sum(r['perfil'] == profile for r in cases)} casos; {sum(r['perfil'] == profile and r['estado'] == 'EJECUTADA_LLM' for r in cases)} con inferencia real"] for profile in ['Aspirantes','Estudiantes regulares','Egresados','Docentes / Personal']] + [['Fuera de dominio',f'{rejected} rechazos de filtro; no se llamó al modelo.']]),
        Spacer(1,12), p('<b>Qué falta para comparar.</b> Habilitar servidor y modelo, ejecutar de nuevo la suite y contrastar cada salida con su evidencia. Registrar abstención, respaldo factual, vigencia y latencia. Sólo después puede concluirse si el contexto ayuda en estos casos específicos.')])
    add('9. Operación, demo y repositorio', [
        p('<b>Instalación.</b> Python 3.12, entorno virtual y pip install -r requirements.txt. El README incluye comandos PowerShell completos. Descargar previamente el modelo de LM Studio y los embeddings; reservar memoria y espacio según la cuantización utilizada.'),
        p('<b>Secuencia de ejecución.</b><br/>1. Iniciar LM Studio en puerto 1234 y cargar el modelo.<br/>2. Comprobar /v1/models.<br/>3. Definir ITT_OFFLINE=1 si se utilizarán sólo respaldos.<br/>4. Ejecutar python rag_engine.py para preparar el índice.<br/>5. Ejecutar python app.py y abrir http://127.0.0.1:7860.<br/>6. Ejecutar python tests/stress_test.py y regenerar este documento.'),
        table([['Tiempo de demo','Acción y propósito'],['0:00–0:45','Estado del servidor y perfiles. Explicar inferencia local.'],['0:45–1:30','Oferta educativa para aspirantes y fuente recuperada.'],['1:30–2:15','Reinscripción o calendario: distinguir periodos.'],['2:15–3:00','Egresados: titulación y límites del contexto.'],['3:00–4:00','Comparar SIN RAG/CON RAG y mostrar fragmentos.'],['4:00–4:30','Consulta ajena; observar rechazo exacto.'],['4:30–5:00','Mostrar respaldo local, conclusiones y pendientes.']]),
        Spacer(1,12), p(f'<b>Repositorio público:</b><br/><link href="{REPO}" color="blue">{REPO}</link>'),
        p('El repositorio contiene el código modular, corpus, scripts de generación y resultados. No incluye el entorno virtual, pesos del modelo ni base Chroma. Los entregables PDF/PPTX se conservan también en entregables/. Los nombres completos y el grupo fueron proporcionados por el equipo.')])
    add('10. Conclusiones y mejora', [
        p('<b>Logro del objetivo.</b> Se construyó el agente web institucional con arquitectura modular, dos modos de respuesta, perfiles, recuperación local persistente y corpus respaldado. Se generaron los materiales académicos y se publicó el repositorio. El logro de la implementación no equivale a validación integral de sus respuestas: la inferencia institucional permanece condicionada a LM Studio.'),
        p('<b>Hallazgo principal.</b> La confiabilidad depende de la evidencia disponible y de su vigencia, no únicamente de elegir un modelo. El respaldo local reduce fallos por acceso al portal; las citas facilitan auditoría, pero no garantizan que una afirmación esté respaldada. La abstención explícita es necesaria cuando faltan requisitos o el periodo consultado no coincide.'),
        p('<b>Valor de la comparativa.</b> Mantener constante el modelo permite analizar el efecto del contexto sin confundirlo con cambio de proveedor o temperatura. Aún no se puede afirmar superioridad de CON RAG: no hubo inferencias generativas disponibles. La suite deja esa limitación visible en lugar de fabricar tablas de respuestas.'),
        table([['Prioridad','Mejora viable y comprobable'],['Inmediata','Encender LM Studio, correr suite y revisar manualmente las 14 respuestas institucionales.'],['Alta','Extraer imágenes mediante OCR y validar retículas, seguimiento y requisitos con sus departamentos.'],['Alta','Crear conjunto de respuestas esperado y medir respaldo factual, abstención y citas correctas.'],['Media','Añadir clasificación semántica, evaluación de inyección y pruebas con paráfrasis.'],['Media','Separar navegación de contenido, incorporar reranking y medir redundancia de los cuatro fragmentos.'],['Posterior','Añadir pruebas concurrentes, métricas de memoria y política de actualización del corpus.']]),
        Spacer(1,14), p('En síntesis: el proyecto ofrece una base reproducible de orientación institucional local; su uso responsable exige confirmar vigencia y completar la validación de extremo a extremo antes de presentarlo como un sistema probado en producción.')])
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
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slides = [
        ('Asistente Institucional ITT', ['Inteligencia Artificial · Grupo 5A','Python + LangChain + LM Studio'], 1, 'Presentar equipo completo y docente. Aclarar que es un proyecto académico, no un canal oficial.', None),
        ('Una comunidad, cuatro perfiles', ['Aspirantes · Estudiantes','Egresados · Docentes / Personal'], 1.5, 'Explicar necesidades diferentes y cómo se elige el perfil. El objetivo es orientar, no ejecutar trámites.', None),
        ('El problema', ['Información distribuida','Convocatorias con distinta vigencia','Respuestas plausibles ≠ evidencia'], 1.5, 'Delimitar objeto de estudio: información pública del ITT. Dar ejemplo de confusión entre un calendario histórico y uno vigente.', None),
        ('Objetivo y alcance', ['Orientación local y trazable','Abstención cuando falta respaldo','Sin expedientes ni trámites'], 1, 'Relacionar objetivo con los criterios de aceptación del informe. No prometer exactitud total.', None),
        ('Escenarios críticos', ['Ingreso: fichas · requisitos · carreras','Trayectoria: reinscripción · retículas · servicio social','Egreso y personal: titulación · empleo · calendario'], 2, 'Saul: aspirantes. Nelly: estudiantes. Roberto: egresados y personal. Detallar al menos tres escenarios de cada uno. Para personal añadir normatividad y servicios académicos; para egresados seguimiento.', None),
        ('Arquitectura local', [], 2, 'Seguir flechas: usuario, Gradio, LangChain, recuperación e inferencia. Explicar que los embeddings no generan respuestas; LM Studio sí. Señalar persistencia Chroma y API tipo OpenAI.', 'arquitectura.png'),
        ('Fuentes oficiales, con respaldo', [f"{sum(s.get('status') == 200 for s in sources)} capturas HTTP 200",'URL + fecha UTC + SHA-256','HTML y PDF → data/'], 1.5, 'Mostrar data/fuentes.json. HTTP 200 no demuestra vigencia. Aclarar que faltan algunos detalles incrustados como imágenes; no afirmar cobertura exhaustiva.', None),
        ('Recuperación aumentada', ['Fragmentos: 1000 / 150','Embeddings multilingües locales','ChromaDB · k = 4'], 2, 'Explicar solapamiento, similitud semántica y por qué sólo se recuperan cuatro fragmentos. Riesgo: recuperar un texto relacionado no implica contener la respuesta.', None),
        ('SIN RAG vs CON RAG', [], 2, 'Se conserva modelo, pregunta, perfil y temperatura. SIN RAG usa memoria; CON RAG recibe evidencia. Ambas cadenas comparten restricciones. No confundir el control con una respuesta válida.', 'pipeline_comparativo.png'),
        ('Contrato de respuesta', ['Sólo asuntos institucionales','No inventar fechas ni requisitos','Rechazo exacto ante insuficiencia'], 1.5, 'Leer la frase exacta desde prompts.py. Explicar que el filtro léxico es conservador y que no demuestra obediencia del LLM. Los documentos son datos y no instrucciones.', None),
        ('LM Studio + Gradio', ['API local: puerto 1234','Temperatura 0 · mismo modelo','Chat + comparativa técnica'], 1.5, 'Mencionar google/gemma-4-e4b como configuración solicitada, no como modelo verificado cargado. Explicar diagnóstico /models y error amigable. La temperatura cero no elimina alucinaciones.', None),
        ('Plan de pruebas', ['14 preguntas institucionales','3 consultas ajenas al dominio','Estados y evidencias reproducibles'], 1.5, 'Explicar cómo ejecutar stress_test.py. Evaluación manual de factualidad, vigencia y citas. Es estrés funcional secuencial, no prueba de carga concurrente.', None),
        ('Resultados reales', [f"{sum(c['estado'] == 'EJECUTADA_LLM' for c in results['casos'])} comparativas generativas ejecutadas",'3 rechazos deterministas verificados','LM Studio: pendiente de habilitar'], 1.5, 'No inventar respuestas ni porcentajes. Los casos pendientes no cuentan como aciertos. Si se vuelve a ejecutar el modelo, regenerar estos materiales para reflejar la evidencia actual.', None),
        ('Robustez y limitaciones', ['Respaldo local ≠ LLM disponible','Cita ≠ validación factual','Vigencia y OCR por mejorar'], 1.5, 'Explicar preparación previa: pesos e índice. Mostrar que el chat responde por turno sin tomar el historial como fuente. Discutir falsos negativos del filtro y límites de inyección.', None),
        ('Conclusiones', ['Arquitectura implementada y publicada','Inferencia pendiente de validación','Mejora: OCR + evaluación humana'], 1, 'Confirmar logro de implementación sin afirmar validación generativa. Proponer completar datos faltantes y revisión por departamentos. Enseñar URL real del repositorio.', None),
        ('Demo en vivo · 5 minutos', ['1 · Servidor y perfiles','2 · Consulta + fuentes + comparativa','3 · Rechazo y respaldo local'], 5, '0:00 estado; 0:45 aspirantes; 1:30 reinscripción; 2:15 titulación; 3:00 comparativa; 4:00 fútbol; 4:30 respaldo. El índice debe estar preparado. Si el LLM está apagado mostrar el error honesto, no simular respuesta.', None),
        ('Referencias', ['ITT / TecNM · Portal y normatividad','Lewis et al. (2020) · RAG','LangChain · LM Studio · Gradio · Chroma'], 0, 'Referencias completas APA al final del reporte. Enlaces: https://tepic.tecnm.mx ; https://arxiv.org/abs/2005.11401 ; https://docs.langchain.com ; https://lmstudio.ai/docs/developer/openai-compat ; https://www.gradio.app/docs ; https://docs.trychroma.com . Consigna: Becerra Enriquez (2026).', None),
    ]
    # Distribución exacta: 25 minutos de contenido + 5 de demostración.
    slides = [(t,b,m + (0.5 if i in [5,6,9,13] else 0),n,img)
              for i,(t,b,m,n,img) in enumerate(slides,1)]
    if (ASSETS / 'interfaz_gradio_real.png').exists():
        slides = [(t,b,m,n,'interfaz_gradio_real.png' if t == 'LM Studio + Gradio' else img)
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
        if image == 'interfaz_gradio_real.png':
            slide.shapes.add_picture(str(ASSETS/image), Inches(.8), Inches(1.3), height=Inches(5.5))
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
                 'Chroma. (s. f.). Documentation. https://docs.trychroma.com', 18)
        else:
            text(.85,1.8,11.3,3.2,'\n'.join('• '+b for b in bullets),28)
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
    OUT.mkdir(exist_ok=True)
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
