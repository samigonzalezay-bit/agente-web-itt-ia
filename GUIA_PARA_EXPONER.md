# Guía breve para exponer · Equipo RSE

## Resumen de 30 segundos
Construimos un asistente web para orientar a aspirantes, estudiantes, egresados y personal del Instituto Tecnológico de Tepic. Funciona localmente con Python, Gradio y Qwen servido por LM Studio. Recupera información institucional de respaldos oficiales mediante embeddings y ChromaDB, y la usa como contexto para responder con fuentes. Permite comparar una respuesta sin documentos con otra basada en evidencia. No realiza trámites y debe abstenerse cuando no tiene información suficiente.

## Reparto sugerido
- **Saul:** problema, objetivo, cuatro perfiles y escenarios de aspirantes.
- **Nelly:** fuentes, arquitectura, fragmentación, embeddings, recuperación y ejemplos de estudiantes.
- **Roberto:** LM Studio, comparación, pruebas, limitaciones y conclusiones.
- La presentación contiene notas por diapositiva para distribuir 25 minutos de explicación y 5 de demo. Ensayar con cronómetro; el tiempo escrito no sustituye el ensayo.

## Preguntas que puede hacer el profesor
**¿Qué parte es inteligencia artificial?** Qwen genera texto; el modelo de embeddings representa consultas y documentos como vectores. Gradio sólo es la interfaz y Chroma almacena/busca los vectores.

**¿Entrenaron Qwen?** No. Se utiliza un modelo previamente entrenado mediante inferencia local. RAG incorpora evidencia al contexto; no modifica los pesos.

**¿Qué es RAG?** Recuperación aumentada por generación: buscar información relevante y suministrarla al modelo antes de generar la respuesta.

**¿Para qué sirven los embeddings?** Para representar significado numéricamente y buscar documentos similares a la consulta. En la configuración final debe explicarse el backend realmente utilizado, no confundir MPNet con Qwen.

**¿Por qué fragmentos de 1000 caracteres con 150 de solapamiento?** Para dividir documentos largos y conservar continuidad entre fragmentos. Es un parámetro de diseño; no se afirma que sea óptimo universalmente.

**¿Qué significa k=4?** Se recuperan hasta cuatro fragmentos en la búsqueda normal. El catálogo y la orientación de admisión tienen rutas documentales específicas, por lo que pueden devolver un solo respaldo.

**¿Por qué hay respuestas sin invocar al LLM?** La identidad, el rechazo léxico y la extracción fiel del catálogo son controles deterministas. Se distinguen de las respuestas generativas en las evidencias; no se cuentan como llamadas a Qwen.

**¿Qué cambia entre SIN RAG y CON RAG?** Se conserva modelo, pregunta, perfil y temperatura. Cambian el contexto documental, las instrucciones específicas y los controles de salida. No es un experimento que aísle exclusivamente el contexto.

**¿Por qué temperatura 0?** Favorece respuestas menos variables. No garantiza verdad ni determinismo absoluto. La comparación con 0.2 y los resultados reales se documentan en el reporte.

**¿Las citas garantizan que todo sea correcto?** No. Se comprueba su relación formal con los fragmentos, pero todavía se debe revisar si cada afirmación está respaldada y si la información es vigente.

**¿Funciona sin Internet?** Después de descargar pesos y preparar el índice, puede consultar los respaldos locales. Necesita que LM Studio esté activo; sin servidor no hay inferencia. La actualización de fuentes sí requiere Internet.

**¿Qué significa la prueba de estrés?** Consultas repetidas en serie para observar errores y tiempos; no acredita carga de muchos usuarios simultáneos.

**¿Qué limitaciones tiene?** Corpus histórico, contenido en imágenes no extraído sistemáticamente, filtro léxico imperfecto, contexto limitado, ausencia de validación administrativa y de un benchmark amplio. No consulta expedientes ni realiza trámites.

## Demo de cinco minutos
1. Mostrar LM Studio, identificador de Qwen, servidor local y selector de los cuatro perfiles.
2. Consultar oferta educativa. Aclarar que se extrae directamente del catálogo verificado.
3. Hacer una consulta generativa de un procedimiento y abrir la fuente citada. Explicar su fecha y alcance.
4. Mostrar SIN RAG / CON RAG con la misma pregunta y los fragmentos recuperados.
5. Pedir una receta o resultado de fútbol: mostrar el rechazo. Explicar que es un control previo al modelo.
6. Cerrar con limitaciones y repositorio. Tener el índice preparado y no simular resultados si el servidor falla.

## Antes de presentar
- Conectar el equipo a corriente y comprobar el puerto 1234 y http://127.0.0.1:7860.
- Ejecutar una consulta de calentamiento y medir su duración antes de exponer.
- Conservar PDF/PPTX y evidencias como respaldo, sin presentarlas como una demo en vivo.
- No introducir datos personales; el asistente es académico, no oficial.
