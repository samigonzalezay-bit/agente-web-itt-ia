# Asistente Institucional ITT · IA aplicada

Agente web local del Instituto Tecnológico de Tepic (TecNM), con LangChain, RAG, ChromaDB, embeddings multilingües y LM Studio. Proyecto académico, **no es un servicio oficial** ni ejecuta trámites.

**Materia:** Inteligencia Artificial · **Grupo:** 5A  
**Docente:** Becerra Enriquez Carlos Alberto  
**Equipo:** Gonzalez Ayala Saul Miguel · Gonzalez Nonato Nelly Esmeralda · Zapien Garcia Roberto Manuel

## Inicio rápido (Windows, Python 3.12)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/descargar_embeddings.py
# En LM Studio: cargar Qwen2.5-1.5B-Instruct Q4_K_M e iniciar servidor en puerto 1234.
Invoke-RestMethod http://localhost:1234/v1/models
$env:ITT_OFFLINE="1"
.\.venv\Scripts\python.exe rag_engine.py
.\.venv\Scripts\python.exe app.py
```

Abrir http://127.0.0.1:7860. La primera preparación descarga embeddings (~1 GB); necesita Internet, espacio y RAM. El modelo de LM Studio se descarga por separado. Se recomienda 16 GB RAM; consumo real depende de cuantización y contexto. No se sustituuye silenciosamente el modelo si falta.

El identificador de chat predeterminado es `qwen2.5-1.5b-instruct`. Si LM Studio muestra otro identificador, consultar `/models` y definir `$env:LM_STUDIO_MODEL="identificador-exacto"`.

## Demo sin Internet

1. Descargar previamente los pesos de LM Studio y preparar el índice con `python rag_engine.py`.
2. Los respaldos oficiales están en `data/`, con URL, fecha UTC y huella en `fuentes.json`.
3. Definir `ITT_OFFLINE=1` para omitir la carga web. Si se ejecutó `scripts/descargar_embeddings.py`, se detecta automáticamente `.models/paraphrase-multilingual-mpnet-base-v2`; se valida el SHA-256 LFS de sus pesos y se registra la revisión en `embeddings_manifest.json`. Alternativamente conservar el caché de Hugging Face o definir `ITT_EMBEDDINGS_PATH` con una carpeta local del modelo.
4. Chroma se persiste en `.chroma/`; no se publica en Git. El cargador local evita depender de las páginas, **no garantiza disponibilidad de pesos ni del LLM**.

## Opción Windows: Nomic servido por LM Studio

Si `/v1/models` anuncia `text-embedding-nomic-embed-text-v1.5`, se puede usar ese modelo de embeddings sin descargar MPNet. El modelo de chat sigue siendo independiente. El índice se reconstruye en otra colección; no se mezclan vectores de ambos modelos.

```powershell
$env:ITT_OFFLINE = '1'
$env:ITT_EMBEDDINGS_BACKEND = 'lmstudio'
$env:LM_STUDIO_MODEL = 'ID exacto del modelo de chat, según /v1/models'
.\.venv\Scripts\python.exe tests/evaluate_local.py conexion
.\.venv\Scripts\python.exe rag_engine.py
.\.venv\Scripts\python.exe tests/retrieval_test.py --no-write
.\.venv\Scripts\python.exe app.py
```

En un equipo de 8 GB, ejecuta un proceso a la vez; después de probar la interfaz, ciérrala antes de las suites. `--no-write` permite comprobar la recuperación sin reemplazar los registros versionados. Para guardar las nuevas pruebas sin sobrescribir resultados, usa un nombre distinto en cada ejecución:

```powershell
.\.venv\Scripts\python.exe tests/evaluate_local.py funcional --output funcional-qwen.json
.\.venv\Scripts\python.exe tests/evaluate_local.py temperatura --output temperatura-qwen.json
.\.venv\Scripts\python.exe tests/evaluate_local.py estres --output estres-qwen.json
```

La prueba de temperatura compara 0 y 0.2 con los mismos fragmentos; la de estrés mide 12 consultas repetidas en serie (concurrencia 1) para detectar errores y tiempos extremos sin saturar la RAM. Ningún estado de ejecución sustituye la revisión humana de citas, vigencia y factualidad.

## Arquitectura

- `app.py`: Gradio, selector de cuatro perfiles, chat y pestaña de evaluación SIN RAG / CON RAG. Las preguntas rápidas siguen como casos de prueba.
- `config.py`: parámetros, rutas y URLs verificadas.
- `prompts.py`: identidad institucional, restricciones y rechazo exacto.
- `rag_engine.py`: WebBaseLoader + respaldos, RecursiveCharacterTextSplitter (1000/150), embeddings MPNet por defecto o Nomic por LM Studio, Chroma persistente y ChatOpenAI a `http://localhost:1234/v1`, temperatura 0 por defecto, hasta 4 fragmentos y priorización de fuentes para temas conocidos.
- `scripts/recopilar_fuentes.py`, `scripts/completar_documentos.py` y `scripts/ampliar_cobertura.py`: capturas verificadas, extracción PDF, retículas y procedimientos SGC 2026. Ejecutar los tres en ese orden para actualizar; después reconstruir índice. HTTP 200 no demuestra vigencia administrativa.
- `scripts/generar_entregables.py`: diagramas, PDF y PPTX reproducibles.
- `scripts/validacion_local.py` y `scripts/validar_entregables.py`: pruebas de arranque, contrato de interfaz, paginación, índice, huellas y tiempos de presentación.
- `scripts/exportar_entrega.py`: ZIP del código sin pesos ni entorno y huellas de los archivos finales.
- `tests/stress_test.py`: 14 consultas institucionales + 3 ajenas al dominio.
- `tests/test_unit.py`: pruebas de política, respaldos y fallos de conexión.

## Pruebas y evidencia

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
.\.venv\Scripts\python.exe tests/stress_test.py
.\.venv\Scripts\python.exe scripts/generar_entregables.py
```

Las respuestas reales, estados, tiempos y fragmentos quedan en `resultados_pruebas.md` y `.json`. Cuando el servidor no está listo se escribe **PENDIENTE**, nunca una respuesta simulada. Los tres rechazos fuera de dominio son del filtro determinista: no son evidencia de obediencia generativa. El reporte se regenera con el estado real de la suite; revisar factualidad manualmente.

Con RAG, las consultas de listado y presencia de un programa usan extracción directa del catálogo institucional verificado. Si el programa no figura, se cita el catálogo consultado sin afirmar que nunca se ofrezca. Las preguntas de ingreso a licenciatura muestran orientación histórica cuando la captura oficial anuncia que la convocatoria aún no se había publicado; se enlaza la página de aspirantes sin inferir requisitos, fechas ni cuotas. `evaluate_local.py` registra estos casos como `CATALOGO_OFICIAL` u `ORIENTACION_HISTORICA`. Las demás respuestas CON RAG se generan con Qwen y contexto recuperado de Chroma; SIN RAG se conserva como control generativo.

La comparación usa el mismo modelo y pregunta con temperatura 0; sólo CON RAG recibe contexto. El filtro y el prompt institucional son comunes. La cadena SIN RAG es un control de conocimiento interno, no una fuente confiable. No se afirma superioridad del RAG sin resultados medidos. No es un benchmark de carga concurrente.

## Cobertura y límites

| Perfil | Casos críticos |
|---|---|
| Aspirantes | convocatoria/fichas, requisitos, oferta educativa |
| Estudiantes | reinscripción, retículas, servicio social, residencias, complementarios |
| Egresados | titulación, bolsa de trabajo, seguimiento |
| Docentes / Personal | calendario, normatividad, servicios académicos |

Puede faltar el contenido detallado de retículas, seguimiento o requisitos incrustados como imagen. En esos casos se orienta al enlace verificado o se rechaza por falta de contexto; no se completan datos por intuición. Documentos 2010/2016 se conservan como históricos y requieren confirmar aplicabilidad con el departamento. El filtro léxico es conservador y puede dar falsos negativos; el prompt no prueba ausencia de alucinaciones. Las fuentes recuperadas no son validación automática. El chat mantiene conversación visual, pero cada turno se trata independientemente para no usar historial como evidencia.

## Privacidad y reproducibilidad

Servidor enlazado sólo a `127.0.0.1`, `share=False`, sin claves reales y sin registrar conversaciones. Inferencia y embeddings locales; actualización web y descarga inicial sí requieren Internet. No introducir datos personales. Se desactiva trazado LangChain y telemetría Chroma mediante variables; no es una auditoría de todas las dependencias. `requirements-lock.txt`, si está presente, registra el entorno probado.

## Guion de demo · 5 minutos

0:00 estado del servidor y perfil aspirante; 0:45 oferta educativa; 1:30 reinscripción/calendario mostrando vigencia; 2:15 titulación y fuente; 3:00 comparativa y cuatro fragmentos; 4:00 pregunta de fútbol con rechazo exacto; 4:30 explicar respaldo local y limitaciones. Preparar índice antes de exponer.

Las fuentes y logos se descargan de infraestructura oficial del ITT con finalidad académica; no implican aval institucional. Referencias y procedencia en `data/fuentes.json` y última página del reporte.
