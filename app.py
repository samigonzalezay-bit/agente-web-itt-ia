"""Interfaz local Gradio: chat institucional y comparación controlada."""
import gradio as gr
from config import PROFILES, QUICK_QUESTIONS, REFUSAL
from rag_engine import get_engine, health, in_domain

CSS = '''.gradio-container {max-width:1180px!important} h1,h2,h3 {color:#17365d}
footer {display:none!important} .itt-header {background:#17365d;color:white;padding:24px;border-radius:12px}
.itt-header h1 {color:white}'''


def ask(question, profile):
    if not question.strip():
        return 'Escribe una consulta institucional.'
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
        gr.HTML('<div class="itt-header"><h1>Asistente Institucional ITT</h1>TecNM · Instituto Tecnológico de Tepic | Proyecto académico · Grupo 5A</div>')
        gr.Markdown('Orientación basada en fuentes oficiales. No sustituye a los departamentos responsables. Los respaldos son una captura histórica; verifica la vigencia de cada convocatoria.')
        profile = gr.Dropdown(PROFILES, value=PROFILES[0], label='Perfil de usuario')
        status = gr.Textbox(value=health()[1], label='Estado de LM Studio', interactive=False)
        gr.Button('Verificar servidor').click(lambda: health()[1], outputs=status)
        with gr.Tab('Asistente Institucional (Chat)'):
            chatbot = gr.Chatbot(label='Conversación institucional', height=380)
            box = gr.Textbox(label='Consulta al ITT')
            with gr.Row():
                quick = [gr.Button(q) for q in QUICK_QUESTIONS[PROFILES[0]]]
            for i, button in enumerate(quick):
                button.click(lambda p, index=i: QUICK_QUESTIONS[p][index], inputs=profile, outputs=box)
            profile.change(lambda p: [gr.update(value=q) for q in QUICK_QUESTIONS[p]], inputs=profile, outputs=quick)
            gr.ChatInterface(chat, chatbot=chatbot, textbox=box, additional_inputs=[profile])
        with gr.Tab('Comparativa Técnica (SIN RAG vs CON RAG)'):
            question = gr.Textbox(label='Misma pregunta para ambas cadenas')
            run = gr.Button('Comparar', variant='primary')
            with gr.Row():
                simple = gr.Textbox(label='SIN RAG · conocimiento interno', lines=12)
                augmented = gr.Textbox(label='CON RAG · fuentes oficiales', lines=12)
            chunks = gr.Textbox(label='Fragmentos recuperados de ChromaDB', lines=14)
            run.click(compare, [question, profile], [simple, augmented, chunks])
    return demo


if __name__ == '__main__':
    build_app().queue(default_concurrency_limit=1).launch(server_name='127.0.0.1', server_port=7860,
                                                         share=False, css=CSS, theme=gr.themes.Soft(primary_hue='blue'))
