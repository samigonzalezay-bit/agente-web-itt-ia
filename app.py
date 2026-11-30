"""Interfaz local Gradio: chat institucional y comparación controlada."""
import logging
import os

for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(variable, '1')

import gradio as gr
from config import IDENTITY, PROFILES, QUICK_QUESTIONS, REFUSAL
from rag_engine import get_engine, health, in_domain, is_identity_question

CSS = '''
.gradio-container {max-width: 1200px !important; background: #fff !important; color: #142b49 !important;
  --body-background-fill: #fff; --body-text-color: #142b49; --block-background-fill: #fff;
  --block-label-text-color: #203b60; --input-background-fill: #fff; --input-text-color: #142b49;}
footer {display: none !important;}
.itt-header {background: #112c50; padding: 22px clamp(18px, 4vw, 38px); border-radius: 18px;}
.itt-header .itt-main-title {color: #fff !important; font-size: clamp(1.45rem, 3.5vw, 2.25rem); margin: 3px 0 5px;}
.itt-header .itt-subtitle, .itt-header .itt-kicker {color: #e5eefc !important; margin: 0;}
.itt-header .itt-kicker {font-size: .78rem; font-weight: 700; letter-spacing: .12em;}
#itt-chat {height: clamp(320px, 60vh, 760px) !important; border: 1px solid #d6e1ee; border-radius: 18px;
  background: #f8fbff; color: #142b49;}
#itt-chat .message, #itt-chat .message p, #itt-chat .placeholder-content {color: #142b49 !important;}
#itt-chat a {color: #254f83 !important; text-decoration: underline;}
#itt-composer {border: 2px solid #7188a6 !important; border-radius: 15px; background: #fff !important;}
#itt-composer:focus-within {border-color: #112c50 !important; box-shadow: 0 0 0 3px #d9e6f7;}
#itt-composer textarea, #itt-composer input {background: #fff !important; color: #0e253f !important; caret-color: #0e253f;}
#itt-composer textarea::placeholder {color: #526680 !important; opacity: 1;}
#itt-composer button {background: #112c50 !important; color: #fff !important; border-radius: 10px; font-weight: 700;}
#itt-composer button:hover {background: #234a7d !important;}
#itt-composer button:focus-visible {outline: 2px solid #234a7d; outline-offset: 2px;}
.itt-note {color: #354d6a !important; font-size: .89rem;}
'''


def ask(question, profile):
    if not question.strip():
        return 'Escribe una consulta institucional.'
    if is_identity_question(question):
        return IDENTITY
    if not in_domain(question):
        return REFUSAL
    ok, msg = health()
    if not ok:
        return msg
    try:
        return get_engine().answer(question, profile)
    except Exception as exc:
        return f'No fue posible completar la consulta ({type(exc).__name__}). Revisa LM Studio y ejecuta python rag_engine.py para preparar el índice. No se inventó una respuesta.'


def chat(question, history, profile):
    # No se envía historial como evidencia: cada turno se recupera de fuentes oficiales.
    return ask(question, profile)


def compare(question, profile):
    if not question.strip():
        return 'Escribe una pregunta.', '', ''
    if is_identity_question(question):
        return IDENTITY, IDENTITY, 'Identidad configurada en la aplicación; no se consultó Chroma ni el modelo.'
    if in_domain(question):
        ok, msg = health()
        if not ok:
            return msg, msg, 'La comparación requiere LM Studio; no se generaron respuestas.'
    try:
        if not in_domain(question):
            return REFUSAL, REFUSAL, 'Rechazo determinista antes del modelo.'
        return get_engine().compare(question, profile)
    except Exception as exc:
        return 'Comparación interrumpida.', f'Error: {type(exc).__name__}. Revisa la terminal.', ''


def build_app():
    with gr.Blocks(title='Asistente Institucional ITT') as demo:
        gr.HTML('<header class="itt-header"><p class="itt-kicker">TECNOLÓGICO NACIONAL DE MÉXICO · TEPIC</p>'
                '<h1 class="itt-main-title">Asistente Virtual ITT</h1>'
                '<p class="itt-subtitle">Orientación institucional con fuentes oficiales · Proyecto académico</p></header>')
        with gr.Row():
            profile = gr.Dropdown(PROFILES, value=PROFILES[0], label='Perfil de usuario', scale=1)
            with gr.Accordion('Estado del servidor', open=False):
                status = gr.Textbox(value=health()[1], label='LM Studio', interactive=False)
                gr.Button('Verificar servidor').click(lambda: health()[1], outputs=status)
        with gr.Tab('Asistente virtual'):
            suggestions = gr.Markdown('**Ejemplos para tu perfil:** ' + ' · '.join(QUICK_QUESTIONS[PROFILES[0]]))
            profile.change(lambda p: '**Ejemplos para tu perfil:** ' + ' · '.join(QUICK_QUESTIONS[p]),
                           inputs=profile, outputs=suggestions)
            chatbot = gr.Chatbot(label='Asistente virtual', show_label=False, elem_id='itt-chat', height=480,
                                 placeholder='### ¡Hola! Soy el Asistente Virtual ITT\n\n'
                                             'Pregúntame sobre admisión, oferta educativa, trámites o servicios del Instituto.')
            box = gr.Textbox(label='Consulta al ITT', show_label=False, elem_id='itt-composer',
                             placeholder='Escribe aquí tu pregunta sobre el ITT...', lines=1, max_lines=4,
                             submit_btn='Enviar')
            gr.ChatInterface(chat, chatbot=chatbot, textbox=box, additional_inputs=[profile],
                             fill_height=False, show_progress='full', concurrency_limit=1)
            gr.HTML('<p class="itt-note">Presiona Enter para enviar. Proyecto académico del equipo RSE; no realiza trámites ni sustituye a los departamentos. No introduzcas datos personales. Verifica la vigencia en la fuente institucional.</p>')
        with gr.Tab('Evaluación técnica (RAG)'):
            question = gr.Textbox(label='Misma pregunta para ambas cadenas')
            run = gr.Button('Comparar', variant='primary')
            with gr.Row():
                simple = gr.Textbox(label='SIN RAG · conocimiento interno', lines=12)
                augmented = gr.Textbox(label='CON RAG · fuentes oficiales', lines=12)
            chunks = gr.Textbox(label='Fragmentos recuperados de ChromaDB', lines=14)
            run.click(compare, [question, profile], [simple, augmented, chunks])
    return demo


if __name__ == '__main__':
    logging.getLogger('rag_engine').setLevel(logging.INFO)
    logging.basicConfig(level=logging.WARNING)
    build_app().queue(default_concurrency_limit=1).launch(server_name='127.0.0.1', server_port=7860,
                                                         share=False, css=CSS, theme=gr.themes.Soft(primary_hue='blue'))
