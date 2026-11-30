# Revisión de requisitos · Proyecto final IA · Equipo RSE

Consigna: `proyecto_ia_2026.pdf`. Esta lista verifica presencia y evidencia, no promete una calificación. Los conteos y hallazgos finales se detallan en el reporte y archivos de pruebas.

## Desarrollo solicitado
| Requisito | Evidencia entregada |
|---|---|
| Definir usuarios y al menos tres casos por perfil | Cuatro perfiles; 14 escenarios institucionales en `config.py` y `tests/stress_test.py`; tabla en el reporte. |
| Personalidad institucional, empática, precisa y restringida al ITT | `prompts.py`, filtro de dominio, controles de citas, rechazo y privacidad; límites documentados. |
| Modelo local e integración LM Studio | Qwen2.5-1.5B-Instruct; API compatible OpenAI en el puerto 1234; evidencia de conexión y pruebas reales. |
| Backend Python e interfaz web | `rag_engine.py`, `app.py`, Gradio, selector de perfil y comparación. |
| Escenarios, temperatura y ajustes | Evidencias funcionales, comparación 0/0.2 y pruebas repetidas; se conservan fallos iniciales y ajustes. |
| RAG y fuentes institucionales | Respaldos con URL y SHA-256, Nomic, Chroma persistente y recuperación por tema. Catálogo y orientación histórica se identifican como deterministas. |

## Reporte (100 puntos)
| Criterio | Peso | Dónde se cubre |
|---|---:|---|
| Portada e índice | 5 | Integrantes, materia, proyecto, logos TecNM/ITT, equipo RSE e índice validado contra páginas. |
| Introducción | 10 | Contexto, alcance y presentación del prototipo. |
| Problema | 15 | Objeto de estudio, pregunta, objetivos, criterios y exclusiones. |
| Metodología | 20 | Perfiles, prompts, fuentes, fragmentación, recuperación, LM Studio, interfaz y protocolo. |
| Resultados | 20 | Datos reales, capturas, pruebas, comparación, temperatura y repetición; límites de cada evidencia. |
| Conclusiones | 15 | Logro como prototipo académico, alcances y mejoras verificables. |
| GitHub | 5 | Enlace dentro del reporte y presentación. |
| Paginación y referencias | 5 | Páginas numeradas, citas y referencias al final. |
| Imágenes y diagramas | 5 | Arquitectura, pipeline y captura real integrados con pie y explicación. |

## Presentación (100 puntos)
| Criterio | Peso | Verificación y responsabilidad |
|---|---:|---|
| Contenido | 40 | Portada, introducción, problema, metodología, resultados y conclusiones. |
| Dominio al exponer | 20 | Requiere que los integrantes estudien y ensayen; apoyo en `GUIA_PARA_EXPONER.md`. No se acredita sólo con tener diapositivas. |
| Demo | 15 | Código ejecutado y evidencia técnica. La demostración en vivo debe hacerse en el equipo de exposición; comprobar servidor e índice ese día. |
| Preguntas | 15 | Guía de preguntas y respuestas; el desempeño oral corresponde al equipo. |
| Formato | 10 | 17 diapositivas numeradas, texto de apoyo, diagramas, referencias y notas con 25 minutos de contenido más 5 de demo. Ensayar la duración real. |

## Advertencias de entrega
- La fecha indicada por el profesor fue **29/11/2026 a las 23:59**. El cierre se realizó el 30/11/2026; no se alteran fechas ni se afirma entrega puntual. La aceptación de un envío posterior depende del docente.
- No se asegura exactitud universal, disponibilidad administrativa ni capacidad concurrente. Una abstención segura no equivale a responder satisfactoriamente una consulta.
- El ZIP excluye pesos, entorno virtual y base Chroma. Para ejecutar en otro equipo se necesita la preparación descrita en README.
- Asunto del correo: **Inteligencia Artificial-RSE-Proyecto**. Los archivos finales usan ese mismo patrón por consistencia; la rúbrica no añade una convención diferente para sus nombres.
