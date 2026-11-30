# Asistente Institucional ITT · IA aplicada

Agente web local del Instituto Tecnológico de Tepic (TecNM), con LangChain, RAG, ChromaDB, embeddings multilingües y LM Studio. Proyecto académico, **no es un servicio oficial** ni ejecuta trámites.

**Materia:** Inteligencia Artificial · **Grupo:** 5A  
**Docente:** Becerra Enriquez Carlos Alberto  
**Equipo RSE:** Gonzalez Ayala Saul Miguel · Gonzalez Nonato Nelly Esmeralda · Zapien Garcia Roberto Manuel

## Inicio rápido (Windows, Python 3.12)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# En LM Studio: cargar Qwen2.5-1.5B-Instruct y Nomic v1.5 e iniciar el servidor en puerto 1234.
Invoke-RestMethod http://localhost:1234/v1/models
$env:ITT_OFFLINE="1"
$env:ITT_EMBEDDINGS_BACKEND="lmstudio"
.\.venv\Scripts\python.exe rag_engine.py
.\.venv\Scripts\python.exe app.py
```

Abrir http://127.0.0.1:7860. Descargar previamente Qwen y Nomic en LM Studio; los archivos usados ocuparon aproximadamente 1.89 GB y 84 MB. La primera indexación necesita ambos modelos disponibles. Se recomienda 16 GB RAM; consumo real depende de cuantización y contexto. No se sustituye silenciosamente el modelo si falta.

El identificador de chat predeterminado es `qwen2.5-1.5b-instruct`. Si LM Studio muestra otro identificador, consultar `/models` y definir `$env:LM_STUDIO_MODEL="identificador-exacto"`.

## Demo sin Internet

1. Descargar previamente los pesos de LM Studio y preparar el índice con `python rag_engine.py`.
2. Los respaldos oficiales están en `data/`, con URL, fecha UTC y huella en `fuentes.json`.
3. Definir `ITT_OFFLINE=1` para omitir la carga web. El cierre usa Nomic local en LM Studio. Como alternativa opcional, definir `ITT_EMBEDDINGS_BACKEND=huggingface` y ejecutar `scripts/descargar_embeddings.py` para MPNet (~1 GB); se detecta `.models/paraphrase-multilingual-mpnet-base-v2` y se registra su revisión y SHA-256 en `embeddings_manifest.json`.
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

### Configuración del cierre (30/11/2026)

Se conservó Qwen2.5-1.5B-Instruct, archivo `qwen2.5-1.5b-instruct-q8_0.gguf` (Q8_0), contexto de 4096 tokens, una ranura de inferencia y ejecución en CPU. El backend de embeddings del cierre es **Nomic v1.5 en LM Studio**, no MPNet. La carga simultánea de MPNet falló por memoria virtual; la ruta alternativa se conserva, pero no se atribuyen a MPNet los resultados finales. Cargar también Nomic y usar `iniciar_demo.bat` o definir `ITT_EMBEDDINGS_BACKEND=lmstudio` antes de los comandos.

Si está disponible el CLI de LM Studio:

```powershell
lms load qwen2.5-1.5b-instruct --gpu off --context-length 4096 --parallel 1 --identifier qwen2.5-1.5b-instruct -y
lms load text-embedding-nomic-embed-text-v1.5 --gpu off -y
lms server start --port 1234
```

La primera indexación se hace en `python rag_engine.py`; no ejecutar varias suites al mismo tiempo. `GUIA_PARA_EXPONER.md` explica el proyecto y las preguntas frecuentes. Las pruebas de temperatura y estrés usan consultas generativas, evitando contar el catálogo determinista como inferencia.

## Arquitectura

- `app.py`: Gradio, selector de cuatro perfiles, chat y pestaña de evaluación SIN RAG / CON RAG. Las preguntas rápidas siguen como casos de prueba.
- `config.py`: parámetros, rutas y URLs verificadas.
- `prompts.py`: identidad institucional, restricciones y rechazo exacto.
- `rag_engine.py`: WebBaseLoader + respaldos, RecursiveCharacterTextSplitter (1000/150), embeddings Nomic por LM Studio (MPNet opcional), Chroma persistente y ChatOpenAI a `http://localhost:1234/v1`, temperatura 0 por defecto, hasta 4 resultados y priorización de fuentes para temas conocidos.
- `scripts/recopilar_fuentes.py`, `scripts/completar_documentos.py` y `scripts/ampliar_cobertura.py`: capturas verificadas, extracción PDF, retículas y procedimientos SGC 2026. Ejecutar los tres en ese orden para actualizar; después reconstruir índice. HTTP 200 no demuestra vigencia administrativa.
- `scripts/generar_entregables.py`: diagramas, PDF y PPTX reproducibles.
- `scripts/validacion_local.py` y `scripts/validar_entregables.py`: pruebas de arranque, contrato de interfaz, paginación, índice, huellas y tiempos de presentación.
- `scripts/exportar_entrega.py`: ZIP del código sin pesos ni entorno y huellas de los archivos finales.
- `tests/stress_test.py`: 14 consultas institucionales + 3 ajenas al dominio.
- `tests/test_unit.py`: pruebas de política, respaldos y fallos de conexión.

## Pruebas y evidencia

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
# Para repetir mediciones nuevas, seguir evaluate_local.py con nombres nuevos (arriba).
# Para reproducir los documentos con las evidencias finales incluidas:
.\.venv\Scripts\python.exe scripts/resumir_cierre.py
.\.venv\Scripts\python.exe scripts/generar_entregables.py
.\.venv\Scripts\python.exe scripts/validar_entregables.py
```

Las respuestas finales, estados, tiempos y fragmentos se integran en `resultados_pruebas.md` y `.json` mediante `scripts/resumir_cierre.py`, a partir de `evidencia_*_final.json` y `revision_documental_final.json`. Las nuevas mediciones no sustituyen automáticamente ese cierre: revisar y seleccionar la evidencia antes de regenerar. `tests/stress_test.py` conserva la suite comparativa original y sus casos, pero no es la fuente del cierre final. Los rechazos del filtro no son evidencia de obediencia generativa; no se simulan respuestas.

Con RAG, las consultas de listado y presencia de un programa usan extracción directa del catálogo institucional verificado. Si el programa no figura, se cita el catálogo consultado sin afirmar que nunca se ofrezca. Las preguntas de ingreso a licenciatura muestran orientación histórica cuando la captura oficial anuncia que la convocatoria aún no se había publicado; se enlaza la página de aspirantes sin inferir requisitos, fechas ni cuotas. `evaluate_local.py` registra estos casos como `CATALOGO_OFICIAL` u `ORIENTACION_HISTORICA`. Las demás respuestas CON RAG se generan con Qwen y contexto recuperado de Chroma; SIN RAG se conserva como control generativo.

La comparación usa el mismo modelo y pregunta con temperatura 0; sólo CON RAG recibe contexto. El filtro y el prompt institucional son comunes. La cadena SIN RAG es un control de conocimiento interno, no una fuente confiable. No se afirma superioridad del RAG sin resultados medidos. No es un benchmark de carga concurrente.

En el cierre se muestran hasta cuatro fragmentos recuperados en la pestaña técnica, pero la generación usa **la fuente prioritaria** para reducir mezclas y errores de cita con el modelo pequeño. Se conserva el respaldo histórico visible. Para consultas reconocidas se antepone una captura verificada de esa página y se usa búsqueda vectorial para completar la evidencia mostrada. Servicio social y residencias se separan por sección para no confundir oficinas o teléfonos. Las preguntas mixtas detectadas fuera del dominio se rechazan completas; es una decisión conservadora, no un clasificador semántico perfecto.

La orientación sobre retículas aclara cuando la captura no confirma su disponibilidad. Si una ruta institucional conocida tiene evidencia pero la salida generada no supera los controles, se ofrece únicamente orientación documental con enlace y una advertencia explícita; `ORIENTACION_TRAS_LLM` no significa que el modelo resolvió la consulta. Las siglas de servicios no se convierten en definiciones inventadas. Todos estos controles son conservadores y no certifican factualidad universal.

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
