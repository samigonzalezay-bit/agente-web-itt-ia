# Cobertura y vigencia de las fuentes

Consulta: 28/11/2026 UTC (27/11/2026 en Tepic). El detalle verificable está en `data/fuentes.json`; las capturas son respaldo académico, no una declaración de vigencia administrativa.

| Necesidad | Evidencia oficial capturada | Precaución |
|---|---|---|
| Admisión, fichas y requisitos | https://tepic.tecnm.mx/aspirantes/licenciatura | La página dice “Convocatoria disponible proximamente”. No hay fechas ni requisitos confirmados para una convocatoria futura. |
| Oferta y retículas | https://tepic.tecnm.mx/ofertaeducativa y 13 páginas de programas | Se capturó información por carrera. No se completan materias, planes o créditos que no estén en los fragmentos. |
| Reinscripción | https://tepic.tecnm.mx/aviso/2026/325 | Publicación agosto–diciembre 2026; no extrapolar al siguiente periodo. |
| Servicio social | https://tepic.tecnm.mx/vinculacion y guía MI TEC enlazada oficialmente | Parte de la guía puede depender de imágenes. Manual TecNM 2016 como referencia histórica. |
| Residencias y complementarios | https://tepic.tecnm.mx/personal/docsNormativos | Incluye documentos 2010/2016; confirmar aplicación al plan de estudios. |
| Titulación y seguimiento | https://tepic.tecnm.mx/egresados y https://tepic.tecnm.mx/tecnologico/sgc/VI | Incluye procedimientos SGC 2026 y formatos de seguimiento; no confundir formularios con requisitos completos de titulación. |
| Bolsa de trabajo | https://tepic.tecnm.mx/vinculacion/bolsaTrabajo | Una vacante visible no garantiza disponibilidad actual. |
| Calendario | https://tepic.tecnm.mx/aviso/2026/327 y https://tepic.tecnm.mx/tecnologico/calendario/ | Comprobar periodo explícito; la mera captura del enlace no contiene necesariamente todas las fechas. |
| Normatividad y servicios | https://tepic.tecnm.mx/personal, /personal/docsNormativos y /tecnologico/sgc/AC | NEXO/EVE son servicios enlazados; no se accede a cuentas ni datos privados. |

Se descartó como fuente de orientación un sistema encontrado en el subdominio `sii.tepic.tecnm.mx/SAE`: su contenido se identifica como otro plantel (Bahía de Banderas). El dominio por sí solo no garantiza que el contenido corresponda al ITT.

## Cómo actualizar

```powershell
.\.venv\Scripts\python.exe scripts/recopilar_fuentes.py
.\.venv\Scripts\python.exe scripts/completar_documentos.py
.\.venv\Scripts\python.exe scripts/ampliar_cobertura.py
.\.venv\Scripts\python.exe rag_engine.py
```

Los recolectores no borran respaldos previos. Revisar manualmente fuentes que dejen de publicarse y su aplicabilidad antes de incorporarlas como vigentes. El RAG no es una autoridad administrativa.
