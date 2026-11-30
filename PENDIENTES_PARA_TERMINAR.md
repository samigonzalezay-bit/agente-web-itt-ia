# Estado del proyecto y pendientes

## Evidencia histórica conservada
- Aplicación Gradio con cuatro perfiles, chat institucional y comparativa SIN RAG / CON RAG.
- Seis pruebas unitarias aprobadas; arranque de Gradio y diagnóstico de servidor desconectado verificados.
- Recuperación local comprobada: 1,387 fragmentos en Chroma y 12 consultas con cuatro fragmentos oficiales cada una. Esto no demuestra exactitud de respuestas generadas.
- Reporte actualizado de 14 páginas y presentación de 17 diapositivas; validación estructural aprobada.
- Evidencias en `validacion_tecnica.json`, `resultados_recuperacion.md`, `registro_validacion.txt` y `assets/`.

## Lo que falta antes de entregar
1. Terminar la descarga y cargar Qwen en LM Studio. El puerto 1234 y los endpoints de modelos y embeddings ya respondieron desde Python; falta validar `/v1/chat/completions` con el modelo de chat.
2. Consultar `http://localhost:1234/v1/models` y configurar `LM_STUDIO_MODEL` con el identificador real. El valor predeterminado del código no acredita que ese modelo esté descargado.
3. Construir el índice completo con el backend Nomic de LM Studio; la prueba acotada no sustituye al índice de la demo. MPNet sigue disponible como ruta alternativa.
4. Seguir el orden del README: conexión, índice, recuperación (`tests/retrieval_test.py --no-write`), Gradio y luego modos `funcional`, `temperatura` y `estres` de `tests/evaluate_local.py`.
5. Revisar manualmente las respuestas institucionales, su respaldo, vigencia y citas. Actualmente hay 14 casos institucionales pendientes y tres rechazos del filtro; no hay resultados generativos aprobados.
6. Probar la demo completa de cinco minutos y guardar capturas reales. No presentar resultados de Ollama como evidencia de LM Studio.
7. Actualizar texto, conclusiones y evidencias del reporte/presentación según los resultados reales; regenerar con `python scripts/generar_entregables.py`, validar con `python scripts/validar_entregables.py` y exportar con `python scripts/exportar_entrega.py`.

## Entrega
- Asunto previsto del correo: `Inteligencia Artificial-RSE-Proyecto`.
- Adjuntar reporte PDF, presentación PPTX y código fuente limpio. Revisar nombres finales antes del envío.
- Los materiales todavía no se consideran una entrega completamente validada: falta la ejecución generativa y la demo con LM Studio.
- Consultar `README.md` para los comandos de instalación y ejecución.

## Cierre de reporte y presentación tras la validación

- El PDF de 14 páginas y el PPTX de 17 diapositivas incorporan los avances técnicos y reservan espacios para las pruebas generativas. El guion suma 25 + 5 minutos; falta ensayarlo realmente. `Vista_Previa_Presentacion.pdf` corresponde a una versión anterior: el PPTX es la referencia vigente.
- Añadir al reporte el modelo y configuración **realmente usados**, evidencia de API y de Gradio, evaluación de casos por perfil, revisión de pertinencia, prueba de temperatura y estrés, y ajustes del prompt con sus regresiones. Aclarar el alcance de los documentos PDF capturados y separar vigencia de disponibilidad de la URL.
- Actualizar resultados, conclusiones, diagramas y notas de la presentación según las pruebas reales; si se elige Nomic, reflejar esa ruta de embeddings. Añadir una captura real de respuesta con fuentes y un rechazo; no presentar capturas antiguas como evidencia generativa.
- Reemplazar los espacios pendientes en `scripts/generar_entregables.py` sólo con resultados verificados. La vista previa PDF se exporta aparte desde el PPTX final. Verificar el formato y cronometrar la exposición y la demo.
