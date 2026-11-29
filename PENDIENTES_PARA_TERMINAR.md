# Estado del proyecto y pendientes

## Avances comprobados
- Aplicación Gradio con cuatro perfiles, chat institucional y comparativa SIN RAG / CON RAG.
- Seis pruebas unitarias aprobadas; arranque de Gradio y diagnóstico de servidor desconectado verificados.
- Recuperación local comprobada: 1,387 fragmentos en Chroma y 12 consultas con cuatro fragmentos oficiales cada una. Esto no demuestra exactitud de respuestas generadas.
- Reporte actualizado de 14 páginas y presentación de 17 diapositivas; validación estructural aprobada.
- Evidencias en `validacion_tecnica.json`, `resultados_recuperacion.md`, `registro_validacion.txt` y `assets/`.

## Lo que falta antes de entregar
1. Configurar LM Studio, descargar/cargar un modelo y habilitar su servidor local en el puerto 1234. La instalación local se realizó, pero no se consiguió conectar su API; no se validó inferencia con LM Studio.
2. Consultar `http://localhost:1234/v1/models` y configurar `LM_STUDIO_MODEL` con el identificador real. El valor predeterminado del código no acredita que ese modelo esté descargado.
3. Preparar los embeddings en el equipo de quien continúe mediante `python scripts/descargar_embeddings.py`; los pesos, el entorno virtual y Chroma no se suben a Git.
4. Ejecutar `python scripts/validacion_local.py`, `python tests/retrieval_test.py` y, con LM Studio activo, `python tests/stress_test.py`.
5. Revisar manualmente las respuestas institucionales, su respaldo, vigencia y citas. Actualmente hay 14 casos institucionales pendientes y tres rechazos del filtro; no hay resultados generativos aprobados.
6. Probar la demo completa de cinco minutos y guardar capturas reales. No presentar resultados de Ollama como evidencia de LM Studio.
7. Actualizar texto, conclusiones y evidencias del reporte/presentación según los resultados reales; regenerar con `python scripts/generar_entregables.py`, validar con `python scripts/validar_entregables.py` y exportar con `python scripts/exportar_entrega.py`.

## Entrega
- Asunto previsto del correo: `Inteligencia Artificial-RSE-Proyecto`.
- Adjuntar reporte PDF, presentación PPTX y código fuente limpio. Revisar nombres finales antes del envío.
- Los materiales todavía no se consideran una entrega completamente validada: falta la ejecución generativa y la demo con LM Studio.
- Consultar `README.md` para los comandos de instalación y ejecución.
