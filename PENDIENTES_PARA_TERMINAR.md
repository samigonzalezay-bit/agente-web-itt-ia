# Estado del cierre · 30/11/2026 · Equipo RSE

Se completó la preparación de los archivos académicos y la validación local del prototipo. Este archivo reemplaza la lista previa de tareas técnicas pendientes.

## Comprobado
- Qwen2.5-1.5B-Instruct Q8_0 en LM Studio; contexto 4096, CPU y una ranura de inferencia.
- Nomic v1.5 local; Chroma con 1,269 fragmentos y 12/12 consultas con fuente principal esperada.
- 14/14 pruebas unitarias.
- 14 consultas institucionales comparadas SIN RAG / CON RAG más seis controles: 34 salidas evaluadas, sin errores de ejecución en el cierre. No todas las rutas invocan al modelo.
- Ocho ejecuciones de temperatura (0 y 0.2) y 12 de estrés secuencial, sin errores de ejecución. Ver resultados completos y revisión documental.
- Chat, comparativa y rechazo probados en navegador; capturas reales en `assets/interfaz_*_final.png`.
- Reporte y presentación regenerables; guía de exposición y revisión de rúbrica incluidas.

## Antes de enviar y exponer
1. Revisar la carpeta final `Inteligencia Artificial-RSE-Proyecto` creada en Descargas mediante `python scripts/preparar_entrega_final.py`.
2. Enviar PDF, PPTX y ZIP con asunto **Inteligencia Artificial-RSE-Proyecto**. No se ha enviado correo automáticamente.
3. Ensayar 25 minutos de contenido y cinco de demo; estudiar `GUIA_PARA_EXPONER.md`.
4. En el equipo de exposición, preparar modelos e índice según README y verificar el servidor antes de empezar.
5. La fecha de la consigna fue 29/11/2026 a las 23:59; la aceptación de un envío posterior depende del docente.

## Límites que no deben ocultarse
Las capturas son históricas. La orientación de retículas no confirma su contenido o disponibilidad; los requisitos actuales requieren consultar la convocatoria. La revisión es documental asistida, no validación administrativa independiente. Una ejecución sin errores no demuestra exactitud universal y el estrés secuencial no acredita concurrencia. Catálogo, orientación histórica, rechazo y otras rutas de respaldo se identifican aparte de la inferencia.

## Reproducción
`tests/evaluate_local.py` conserva cada ejecución en un JSON nuevo. `scripts/resumir_cierre.py` integra las evidencias finales y su revisión; `scripts/generar_entregables.py` crea PDF/PPTX; `scripts/validar_entregables.py` controla la estructura y `scripts/preparar_entrega_final.py` arma el paquete limpio. Los intentos previos con fallos se conservan como historial y no se contabilizan como éxitos.
