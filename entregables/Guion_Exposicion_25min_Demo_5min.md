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
Saul: aspirantes. Nelly: estudiantes. Roberto: egresados y personal. Detallar los tres escenarios visibles por perfil. En estudiantes agregar residencias y créditos complementarios: 14 casos institucionales en total.

## 6. Arquitectura local (2.5 min)
Seguir flechas: usuario, Gradio, LangChain, recuperación e inferencia. Explicar que los embeddings no generan respuestas; LM Studio sí. Señalar persistencia Chroma y API tipo OpenAI.

## 7. Fuentes oficiales, con respaldo (1.5 min)
Mostrar data/fuentes.json. Se verificaron las URL y las huellas de los respaldos; no se certificó vigencia administrativa. Algunos detalles están en imágenes o enlaces.

## 8. Recuperación aumentada (2 min)
Explicar solapamiento y similitud dentro del tema. Chroma guarda colecciones independientes. Una ruta esperada o un fragmento relacionado no prueban factualidad.

## 9. SIN RAG vs CON RAG (2.5 min)
Se conserva modelo, pregunta, perfil y temperatura. SIN RAG usa memoria; CON RAG recibe evidencia. Además del contexto cambian instrucciones específicas. No confundir el control con orientación oficial.

## 10. Contrato de respuesta (1.5 min)
Leer la frase exacta desde prompts.py. Explicar que el filtro léxico es conservador y que no demuestra obediencia del LLM. Los documentos son datos y no instrucciones.

## 11. LM Studio + Gradio (1.5 min)
Qwen genera respuestas; Nomic calcula vectores. Configuración: CPU, contexto 4096, una ranura y temperatura 0. Mostrar la captura real y aclarar que no es un canal oficial.

## 12. Plan de pruebas (1.5 min)
Usar tests/evaluate_local.py. Revisar citas, vigencia, abstención y factualidad. En temperatura se conservan preguntas y fragmentos. En estrés se registran errores y p95; no se mide concurrencia.

## 13. Resultados observados (2 min)
Se revisan las 14 consultas institucionales contra sus respaldos. Las orientaciones históricas no confirman requisitos actuales; la consulta de retículas se limita a navegación porque el corpus no confirma su contenido. Los errores de ejecución se separan de la suficiencia de la respuesta. SIN RAG presentó afirmaciones no respaldadas, por lo que se conserva sólo como control técnico. En esta muestra de cuatro consultas, 0 y 0.2 produjeron orientación equivalente o pequeñas variaciones de redacción; no se observa una ventaja suficiente para aumentar la temperatura. Se conserva 0 por precaución, sin afirmar un óptimo estadístico ni determinismo absoluto. Estrés en serie: 0 errores; no se prueba concurrencia.

## 14. Robustez y limitaciones (1.5 min)
Explicar preparación previa: pesos e índice. Mostrar que el chat responde por turno sin tomar el historial como fuente. Discutir falsos negativos del filtro y límites de inyección.

## 15. Conclusiones (1 min)
Se cumplió la implementación académica y se ejecutaron las pruebas descritas. No se certifica uso administrativo ni superioridad universal del RAG. Explicar los casos insuficientes que permanezcan en la revisión y mostrar GitHub.

## 16. Demo en vivo · 5 minutos (5 min)
0:00 estado; 0:45 aspirantes; 1:30 reinscripción; 2:15 titulación; 3:00 comparativa; 4:00 fútbol; 4:30 respaldo. El índice debe estar preparado. Si el LLM está apagado mostrar el error honesto, no simular respuesta.

## 17. Referencias (0 min)
Referencias completas APA al final del reporte. Enlaces: https://tepic.tecnm.mx ; https://arxiv.org/abs/2005.11401 ; https://docs.langchain.com ; https://lmstudio.ai/docs/developer/openai-compat ; https://www.gradio.app/docs ; https://docs.trychroma.com . Consigna: Becerra Enriquez (2026).

Tiempo de contenido: 25 min. Demo: 5 min.
