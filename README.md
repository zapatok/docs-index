# Biblioteca de prevención de riesgos (Chile)

Buscador sobre **5.929 documentos** (1.246 normas, guías y fichas técnicas de 24.679 páginas + 4.683 dictámenes DT de 1 página, 29.362 páginas, 82.964 fragmentos) de normativa chilena de seguridad y
salud laboral, indexados a nivel de artículo con cita verificable y **estado de vigencia** por documento.

**Buscador:** https://zapatok.github.io/docs-index/

| | |
|---|---|
| documentos | 1.246 normas y guías (1.246 archivos en disco; 326 en el release `pdfs-v1`) + 4.683 dictámenes DT |
| páginas | 29.362 (24.679 de normas y guías + 4.683 de dictámenes) |
| fragmentos únicos | 82.964 |
| vigencia verificada | 141 vigentes, 4 derogados, 2 desactualizados, 83 NCh no vigentes o reemplazadas, 38 sin verificar, 58 no normativos |
| leídos por OCR | 11 documentos / 293 páginas |
| búsqueda | léxica (tsvector español) + semántica (pgvector 384d) + fusión RRF |
| infraestructura | Neon Postgres serverless, rol de solo lectura, sin backend propio |

## Contenido

- `index.html` · buscador web (filtros por categoría, copiar cita, ver completo).
- `API.md` · cómo consultar: HTTP+SQL, servidor MCP, CLI.
- `AGENTS.md` · instrucciones para que un agente IA use la base sin inventar artículos.
- `tools/kb.py` · cliente/CLI (`buscar`, `fragmento`, `contexto`, `documento`, `documentos`, `articulo`).
- `tools/kb_mcp.py` · servidor MCP por stdio con 9 herramientas (incluye vigencia).
- `INICIO.md` · perfil en 4 preguntas, arranque en 60 segundos y reglas de citación.
- `EJEMPLOS.md` · tres consultas resueltas de punta a punta con salida real.
- `GLOSARIO.md` · 92 siglas y jerga chilena (PREXOR, CPHS, TMERT, PLANESI…).
- `VIGENCIA.md` · cómo se determinó el estado de cada norma y cómo refrescarlo.
- `llms.txt` · índice compacto para un agente que lee un solo archivo.
- Release `datos-v1` · `chunks.jsonl`, `docs.jsonl`, `catalogo.csv`, `biblioteca.db`, `emb.npy`.

## Cómo se generó

`pdftotext -layout` por página → chunks ≤1.500 caracteres sin cruzar página → detección de
`Art. N` y encabezados → OCR con tesseract (spa, 200 dpi) en los 11 escaneados → carga a
Postgres con `tsvector('spanish')` y `vector(384)` → índices GIN + HNSW (coseno).

Reproducible: ver `_meta/build_index2.py`, `_meta/ocr.py`, `_meta/embed.py`, `_meta/load_cloud.py`.

## Documentos de contexto

- [REVISTA.md](REVISTA.md) — acta del proyecto: qué se construyó, qué se rompió y cómo se resolvió, qué falta y qué se descarta.
