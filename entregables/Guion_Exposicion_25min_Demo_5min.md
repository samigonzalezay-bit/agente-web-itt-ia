# Guion de exposición · 25 minutos + 5 de demo

## 1. Asistente Institucional ITT (1 min)
Presentar equipo completo y docente. Aclarar que es un proyecto académico, no un canal oficial.

## 2. Una comunidad, cuatro perfiles (1.5 min)
Explicar necesidades diferentes y cómo se elige el perfil. El objetivo es orientar, no ejecutar trámites.

## 3. El problema (1.5 min)
Delimitar objeto de estudio: información pública del ITT. Dar ejemplo de confusión entre un calendario histórico y uno vigente.

## 4. Objetivo y alcance (1 min)
Relacionar objetivo con los criterios de aceptación del informe. No prometer exactitud total.

## 5. Escenarios críticos (2.5 min)
Saul: aspirantes. Nelly: estudiantes. Roberto: egresados y personal. Detallar al menos tres escenarios de cada uno. Para personal añadir normatividad y servicios académicos; para egresados seguimiento.

## 6. Arquitectura local (2.5 min)
Seguir flechas: usuario, Gradio, LangChain, recuperación e inferencia. Explicar que los embeddings no generan respuestas; LM Studio sí. Señalar persistencia Chroma y API tipo OpenAI.

## 7. Fuentes oficiales, con respaldo (1.5 min)
Mostrar data/fuentes.json. HTTP 200 no demuestra vigencia. Aclarar que faltan algunos detalles incrustados como imágenes; no afirmar cobertura exhaustiva.

## 8. Recuperación aumentada (2 min)
Explicar solapamiento, similitud semántica y por qué sólo se recuperan cuatro fragmentos. Riesgo: recuperar un texto relacionado no implica contener la respuesta.

## 9. SIN RAG vs CON RAG (2.5 min)
Se conserva modelo, pregunta, perfil y temperatura. SIN RAG usa memoria; CON RAG recibe evidencia. Ambas cadenas comparten restricciones. No confundir el control con una respuesta válida.

## 10. Contrato de respuesta (1.5 min)
Leer la frase exacta desde prompts.py. Explicar que el filtro léxico es conservador y que no demuestra obediencia del LLM. Los documentos son datos y no instrucciones.

## 11. LM Studio + Gradio (1.5 min)
Mencionar google/gemma-4-e4b como configuración solicitada, no como modelo verificado cargado. Explicar diagnóstico /models y error amigable. La temperatura cero no elimina alucinaciones.

## 12. Plan de pruebas (1.5 min)
Explicar cómo ejecutar stress_test.py. Evaluación manual de factualidad, vigencia y citas. Es estrés funcional secuencial, no prueba de carga concurrente.

## 13. Resultados reales (2 min)
No inventar respuestas ni porcentajes. Los casos pendientes no cuentan como aciertos. Si se vuelve a ejecutar el modelo, regenerar estos materiales para reflejar la evidencia actual.

## 14. Robustez y limitaciones (1.5 min)
Explicar preparación previa: pesos e índice. Mostrar que el chat responde por turno sin tomar el historial como fuente. Discutir falsos negativos del filtro y límites de inyección.

## 15. Conclusiones (1 min)
Confirmar logro de implementación sin afirmar validación generativa. Proponer completar datos faltantes y revisión por departamentos. Enseñar URL real del repositorio.

## 16. Demo en vivo · 5 minutos (5 min)
0:00 estado; 0:45 aspirantes; 1:30 reinscripción; 2:15 titulación; 3:00 comparativa; 4:00 fútbol; 4:30 respaldo. El índice debe estar preparado. Si el LLM está apagado mostrar el error honesto, no simular respuesta.

## 17. Referencias (0 min)
Referencias completas APA al final del reporte. Enlaces: https://tepic.tecnm.mx ; https://arxiv.org/abs/2005.11401 ; https://docs.langchain.com ; https://lmstudio.ai/docs/developer/openai-compat ; https://www.gradio.app/docs ; https://docs.trychroma.com . Consigna: Becerra Enriquez (2026).

Tiempo de contenido: 25 min. Demo: 5 min.
