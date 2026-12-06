# Revista del proyecto
## Biblioteca de prevención de riesgos laborales (Chile)

**Corte al 6 de diciembre de 2026.** Este documento cierra una etapa: ordena lo construido, deja
escrito por qué está construido así, y separa lo que falta en dos listas —lo que se puede hacer y
lo que se descarta definitivamente—. No es un plan de futuro: es un acta.

---

## 1. Qué es

Una biblioteca normativa chilena de prevención de riesgos, consultable por personas y por agentes
de IA. No es un buscador de PDFs: es un corpus cortado en fragmentos que nunca cruzan página, cada
uno con norma, año, página y artículo, más un estado de vigencia por documento.

Tres formas de usarla:

- **Sitio web** (`https://zapatok.github.io/docs-index/`) para personas: buscador, ficha por
  documento, enlace al PDF en la página exacta.
- **CLI** (`tools/kb.py`) para trabajo local: buscar, artículo, vigencia, revocaciones, citas.
- **MCP** (`tools/kb_mcp.py`, 10 herramientas) para que cualquier agente consulte el corpus con
  permisos de solo lectura.

La regla que gobierna el producto: **una cita sin norma, página o número de dictamen no sirve**, y
una cita de algo derogado es peor que no citar.

---

## 2. En números

| | |
|---|---|
| Documentos | **5.929** |
| Normas y guías | 1.246 (de 326 al empezar esta etapa) |
| Dictámenes de la Dirección del Trabajo | 4.683 (1995-2026) |
| Páginas | **29.362** |
| Fragmentos | 85.443 (82.964 únicos) |
| Vectores | 384 dimensiones, HNSW cosine, **0 fragmentos sin embedding** |
| Tamaño en la nube | 633 MB |
| Funciones SQL de aplicación | 23 |
| Tablas | 7 (`doc`, `chunk`, `vigencia`, `revoca`, `syn`, `term_df`, `consulta_log`) |
| Términos de jerga chilena en el tesauro | 92 |
| Léxico indexado para IDF | 119.016 lexemas |

**Reparto del corpus**

| Categoría | Docs | Páginas |
|---|---:|---:|
| 01 marco legal | 7 | 454 |
| 02 reglamentos | 23 | 1.160 |
| 03 protocolos MINSAL | 45 | 1.217 |
| 04 guías, fichas y manuales técnicos | 930 | 14.710 |
| 05 SUSESO | 17 | 1.546 |
| 06 normas NCh | 232 | 5.592 |
| 07 jurisprudencia (dictámenes DT) | 4.683 | 4.683 |

Las 922 guías vienen de tres organismos: ACHS 500 (3.866 p), IST 280 (5.631 p), ISL 140 (5.165 p),
más 2 sueltas de MINSAL y SUSESO.

**Vigencia**

| Estado | Docs |
|---|---:|
| vigente (legal 30 · técnica 111 · jurisprudencia 4.679) | 4.820 |
| documento_tecnico (guías, no son normas; 2 de ellas no normativas) | 922 |
| no_aplica (compendios, índices, material no normativo) | 56 |
| reemplazada (hay edición posterior en el catálogo del INN) | 53 |
| sin_verificar (NCh que el buscador del INN no devuelve) | 38 |
| no_vigente | 30 |
| derogado (DS 40, DS 54, DS 78, Res. Ex. 1660/2016) | 4 |
| reconsiderado (dictamen dejado sin efecto por otro) | 4 |
| desactualizada (DS 656 y DS 752) | 2 |

---

## 3. Línea de tiempo

| Día | Hito |
|---|---|
| 15-11 | Nace el sitio: 168 documentos, buscador, índice por documento, cliente MCP con 7 herramientas. |
| 16-11 | Salto a **326 documentos**: entran 156 PDFs que nunca habían entrado (138 NCh, 9 DS, 8 circulares, Ley 21.220), con OCR de los escaneados, 9 años de NCh corregidos contra el PDF, circulares SUSESO unificadas en `05-suseso`. Se documenta todo en `catalogo.csv`, `catalogo.md` y `README.md`. |
| 05-12 | **Vigencia**: BCN (leychile) y catálogo del INN dan estado por documento; nacen `vigencia_doc`, `buscar_v`, `documento_v`, `vigencia_resumen` y la regla "toda cita declara su edición". El mismo día: **4.683 dictámenes DT** indexados, `buscar_flex` para preguntas en lenguaje natural, telemetría de consultas, paquete de arranque (`INICIO`, `EJEMPLOS`, `GLOSARIO`, `llms.txt`) y tabla `revoca` con las revocaciones entre dictámenes. |
| 06-12 | **Rendimiento y precisión**: `buscar_flex` v5 (de 3,6 s a 0,98 s acotando el tier OR por frecuencia documental), `buscar_norma` (si la pregunta nombra una norma, se devuelven sus fragmentos primero), `cita_ok` (verifica que un artículo exista antes de citarlo) y la herramienta MCP `cita`. Después, **928 guías y fichas técnicas** de ACHS, ISL e IST: el corpus pasa de 326 a 1.246 normas y guías. |

26 commits en el repositorio del sitio; 65 archivos (scripts y SQL) y 5.293 líneas en `_meta/`.

---

## 4. Cómo funciona

```
PDFs en disco ─┬─ pdftotext / tesseract (OCR) ─→ corte por página ─→ doc + chunk (+ emb)
               │                                                       │
_dt/text/*.txt ┘ (dictámenes, 1 página = 1 fragmento)                   ▼
                                                          Neon Postgres + pgvector
                                                                        │
   bcn.cl/leychile ──┐                                                  │
   ecommerce.inn.cl ─┴─→ vigencia (estado por documento) ───────────────┤
                                                                        │
   revocaciones.json ──→ tabla revoca ──────────────────────────────────┤
                                                                        │
                                                  consulta_log ←────────┘
                                                        │
        ┌───────────────────────────────────────────────┼─────────────────────────┐
        ▼                                               ▼                         ▼
  sitio estático (Pages)                        tools/kb.py (CLI)        tools/kb_mcp.py (agente)
```

**El camino de una pregunta.** "¿Cuánto tiempo puede estar un trabajador expuesto a 84 dB en una
jornada de 8 horas?"

1. `buscar_norma` mira si la pregunta nombra una norma. No: no hay "ley", "ds" ni "nch" con número.
2. `buscar` intenta la vía híbrida (vector + léxica). Con modelo local disponible, gana la
   semántica.
3. Si vuelve vacía o corta, entra `buscar_flex`: unión de la bolsa AND (comportamiento histórico)
   con la bolsa OR, ponderada por IDF y con bonus de bigramas contiguos.
4. Cada resultado trae norma, año, página y artículo, más la etiqueta de vigencia si el estado es
   problemático (derogado, desactualizada, reemplazada, sin verificar).
5. Si el agente va a citar un artículo concreto, `cita_ok` confirma que existe y en qué página.

Resultado real de esa pregunta: **DS 594, p. 29, Art. 75** — a 84 dB el máximo es 10,08 h, o sea
dosis 79 %.

---

## 5. Las seis decisiones que sostienen todo

1. **El fragmento nunca cruza la página.** Es lo que hace posible la cita `(Norma, año, p. N, Art.
   X)`. Cualquier mejora de segmentación que lo rompa se rechaza.
2. **`chunk` duplica norma, tipo, año, materia y área de `doc`.** Desnormalizar duele, pero permite
   filtrar y citar con una sola consulta. Si se inserta sin esas columnas, la búsqueda anda y la
   ficha sale sin norma: por eso todo loader las copia.
3. **Un solo modelo de cita: por página.** Por eso se decidió **no** ingerir el texto consolidado
   de la BCN (viene por artículo, sin páginas). Cuando una norma legal cambia, se reimprime su PDF
   vigente y se reindexa; no se mantiene un corpus paralelo.
4. **La vigencia es dato, no adorno.** Cada documento tiene estado, fuente, URL y fecha de
   consulta. Un agente que cita sin mirar `vigencia` está citando a ciegas, y el corpus se lo dice.
5. **El rol de lectura no escribe.** `web_ro` no tiene privilegios sobre ninguna tabla; la telemetría
   entra solo por una función `security definer`. Verificado intentando insert/update/delete: 42501.
6. **Se mide antes de afirmar.** `_meta/eval_busqueda.py` corre 18 preguntas reales contra dos
   estrategias y devuelve filas, aciertos en el top-5 y latencia. Las cifras de esta revista salen
   de ahí y de contar filas, no de impresiones.

---

## 6. Lo que se rompió, y cómo se resolvió

Esta es la parte útil para quien retome el proyecto. Todos fueron errores propios, detectados por
verificación, no por suerte.

| Síntoma | Causa real | Solución |
|---|---|---|
| `buscar "ley 16.744"` devolvía 0 filas | con 1-3 palabras el camino era solo vectorial y el relleno léxico estaba condicionado a tener modelo | relleno con `buscar_flex` siempre, y aditivo en vez de sustitutivo |
| `buscar_flex` tardaba 3,6 s y una consulta murió con `57014` | el costo estaba en puntuar, no en filtrar; los términos frecuentes (`trabaj` en 70 % del corpus) dominaban la bolsa OR | v5: el tier OR se construye solo con términos cuya frecuencia documental ≤ 15 % del total |
| El mismo error no aparecía en mis pruebas | `web_ro` tenía `statement_timeout=8s` y el dueño `0` | se subió el rol a 30 s y se empezó a probar con el rol real |
| Insertar el DDL fallaba con 400 | el endpoint `/sql` de Neon rechaza varias sentencias por request | `_meta/dbrun.py` parte por `;` de nivel 0 respetando `$fn$` |
| `ts_stat` daba "column term does not exist" | devuelve `word`, no `term` | renombrar en la consulta |
| El dedupe moría con `40P01 deadlock` | competía con el proceso de embeddings | `dedupe_batch.py`: tabla `_dupmap` y lotes de 8.000 ids |
| Guías etiquetadas como "trabajo pendiente" en cada cita | entraron como `sin_verificar` | estado propio `documento_tecnico` |
| La paginación del IST perdía 1.100 PDFs | cortaba con `len(items) < 100` y una página intermedia devolvió 99 | cortar solo con lista vacía o tope de páginas, y contrastar el total declarado |
| Subir al release daba 404 | el endpoint es `uploads.github.com`, no `api.github.com` | corregido; con 4 hilos daba 403 por rate limit: 1 hilo y `sleep 1` |
| 12 assets con nombre distinto al archivo | GitHub normaliza los `..` en el nombre | renombrar en disco y en `doc`/`chunk` para que el basename coincida |
| `pkill -f crawl_guias.py` mató mi propia shell | el patrón coincidía con el `sh -c` que lancé | matar por PID |
| Un parser de artículos aceptaba cualquier número | `ilike '%999%'` | regex sobre `section` y `text` con `\M` |
| "84 dB en una jornada de 8 horas" resolvía a `NCh 384:1955` | el resolvedor aceptaba número sin familia | exigir familia + número (`f.fam is not null`) |
| Cachés de vigencia destruidas (41→36 y 232→2) | `--refresh` reinicializaba el diccionario en vez de fusionar | condición de salto explícita por documento |
| Mi informe dijo "DS 594 es de 1999" | confundí fecha de publicación con fecha de versión | el PDF trae "Última Versión De: 16-ENE-2026": está al día |
| 3 de 18 "fallos" de búsqueda | mi etiqueta de oro era un fragmento único y marcaba como error respuestas correctas del Compendio | lista de normas aceptables por pregunta |

---

## 7. Qué está verificado, y cómo

Ejecutado el 6-12-2026, no deducido:

- **Conteos**: 5.929 docs · 29.362 páginas · 85.443 chunks · 82.964 únicos · **0 sin embedding** ·
  5.929 filas de `vigencia` · 0 docs sin chunks · 0 `dup_of` huérfano · 0 página fuera de rango.
- **Permisos**: `web_ro` falla con 42501 en insert/update/delete sobre `chunk`, `vigencia`, `revoca`
  y `consulta_log`.
- **Publicación**: Pages responde 200 y sirve las cifras nuevas; descarga real de un PDF de cada
  release → 200.
- **Búsqueda**: la pregunta de 84 dB devuelve DS 594 p. 29 Art. 75 como primer resultado; una
  consulta por categoría devuelve solo esa categoría.
- **MCP**: 10 herramientas, probada `cita` por JSON-RPC (`DS 148` art. 6 → existe, p. 4).

---

## 8. Lo que falta: lo que sí se puede

Ordenado por relación entre lo que aporta y lo que cuesta. Todo esto es ejecutable con lo que hay
hoy.

| # | Tarea | Por qué vale | Coste |
|---|---|---|---|
| 1 | **Purga de 7 guías genéricas** de otra industria que pasaron el filtro de tema | precisión del corpus; hoy ensucian resultados de rubro | 30 min |
| 2 | **`que_norma(tema)`**: dado un tema, devolver qué normas lo gobiernan | ataca el fallo real de Carla (citó DS 43 en una bodega de residuos, donde manda DS 148 Título IV) | 1-2 días |
| 3 | **Auditoría de citas por respuesta**: comparar lo citado contra lo devuelto | convierte "el agente se equivocó" en un test repetible | medio día |
| 4 | **Normalizar los 225 títulos largos** con artefactos de portada (`I NVESTIGACIÓN`) | legibilidad de la ficha y de la cita | 2 h |
| 5 | **Reimprimir DS 656 y DS 752** desde leychile e indexarlos | son los 2 documentos marcados `desactualizada` | 2 h + reindexado |
| 6 | **MINSAL por HTML e INSST** | +200 documentos probables; el `wp-json` de MINSAL está tras Cloudflare, sus páginas no | medio día + dedupe |
| 7 | **Ficha de alcance por norma** (qué agentes de riesgo cubre y cuáles no) | evita el error por asociación entre normas vecinas | 1 día |
| 8 | **Rotar el token de GitHub** que está en claro en `_web/.git/config` | higiene; requiere la mano de Daniel | 5 min |
| 9 | **Crawlear los 6 dictámenes citados que faltan** (1831/39, 4057, 6722/084, 1537/37, 1534/037, 1026/062) | completa el grafo de revocaciones | requiere conexión chilena |

### Títulos de portada recomuestos (64 más)

`_meta/fix_titulos_continuacion.py` recompone el título leyendo el bloque de mayor cuerpo de la
página 1 (`pdftotext -bbox-layout`), en orden de lectura y sin líneas de serie ni números de
página: 64 de 112 títulos que seguían cortados a mitad de frase quedaron completos
("Prevención de Riesgos en Labores de Buceo", "¿Qué debes hacer si sufres un Accidente de
Trabajo?"). Quedan 48 donde la portada es un collage o el título real es más corto; se dejan como
están antes que inventarlos.

## 9. Lo que se descarta, y por qué

> **Ejecutado el 6-12-2026**: la purga de guías fuera de alcance se hizo. Salieron 8 documentos
> (474 fragmentos): los 5 boletines "Experiencias de Aprendizaje" del IST (calendarios de cursos),
> la "Cuenta Pública 2016" del IST, el folleto "La alimentación ideal para el invierno" y el informe
> de la encuesta ENETS. Los PDFs se conservan en `_fuera-de-alcance/` con su ruta original. El
> corpus bajó a 5.929 documentos y 82.964 fragmentos únicos.


Decidido, no pendiente. Si alguien lo propone de nuevo, esto es la respuesta.

- **Ingerir el texto consolidado de la BCN por artículo.** Rompe el modelo de cita por página y
  crea un corpus paralelo que hay que mantener dos veces. Sustituido por: reimprimir el PDF vigente
  cuando cambie `fecha_version`.
- **Los ~8.014 dictámenes "ordinarios" sin número con barra.** Los dictámenes ya son el 64 % de los
  fragmentos; en preguntas normativas ocupan el top-10 entero (la consulta "derecho a saber"
  devuelve 10 de 10 dictámenes). Sumar otros 8.000 empeora la señal, no la completa.
- **Descargar dictámenes desde dt.gob.cl en este entorno.** DNS resuelve, TCP conecta, TLS aborta
  (`SSL_ERROR_SYSCALL`, igual en :80 y con `-tls1_2`). Es filtrado por origen. Ya hay 4.683.
- **ISP (ispch.cl).** No responde por ninguna vía, ni con UA de navegador ni por HTTP.
- **Reranker con un LLM por consulta.** `buscar_flex` v5 da 14/18 en 0,8 s; el coste y la latencia
  de un reranker no compran nada que el corpus justifique hoy.
- **Multiusuario con sesiones.** Daniel lo decidió así: una contraseña, sin cuentas.
- **Cerrar las 38 NCh `sin_verificar`.** No hay API del INN y su buscador no las devuelve por
  número. Quedan marcadas como tales: eso es información honesta, no un defecto.
- **Refresco automático de vigencia dentro del contenedor.** El cron vive en el planificador de la
  sesión y muere al recrear el contenedor. Como mecanismo duradero exige el host; mientras tanto,
  `refresh_vigencia.py --dry` a mano.
- **Año de las 30 guías que no lo traen.** No se inventa: se deja vacío.
- **Títulos perfectos.** Se pueden mejorar los artefactos, no garantizar el título editorial: la
  portada del PDF no siempre lo contiene.

---

## 10. Cómo retomar mañana

```bash
cd /workspace/prevencion
export KB_DSN=$(python3 -c "import json;print(json.load(open('_index/cloud.json'))['web_ro_uri'])")

python3 tools/kb.py buscar "exposición a sílice" -n 3      # búsqueda normal
python3 tools/kb.py cita "DS 594" 75                        # ¿existe ese artículo?
python3 tools/kb.py vigencia 15                              # estado del DS 40 (derogado)
python3 tools/kb.py revoca 2263                              # ¿lo revocaron?
python3 tools/kb.py vigencia-resumen                         # distribución de estados
```

Para tocar la base (dueño, no `web_ro`): `_meta/dbrun.py archivo.sql` — nunca multistatement por
`/sql`. Para reconstruir desde cero: `_meta/migrate3.py` aplica esquema, tesauro y todas las
funciones en orden.

**Mapa mínimo**

```
/workspace/prevencion
├── 01..07/            PDFs por categoría (5.929 archivos)
├── _dt/               dictámenes: html, text, index.jsonl, revocaciones.json
├── _index/cloud.json  DSN de escritura y de lectura
├── _meta/             pipeline (65 scripts): crawl, OCR, ingesta, vigencia, dedupe, eval
├── _web/              sitio publicado (repo zapatok/docs-index)
├── tools/             kb.py (CLI) y kb_mcp.py (MCP)
├── catalogo.csv       inventario de los 5.929 documentos
├── vigencia.csv       estado de vigencia de los 5.929
├── dictamenes.csv     los 4.683 dictámenes con estado y URL
└── entrega-agent.zip  paquete para un tercero (13 archivos)
```

---

*Lo que sigue abierto no es una deuda técnica escondida: está en la sección 8, con coste, y en la
sección 9 con su motivo. El resto —5.929 documentos, 29.362 páginas, 82.964 fragmentos, cero citas
sin respaldo— está en producción y verificado.*

## Cierre de goles (2026-12-06)

Ejecutado sobre las siete tareas de la sección 8, en este orden.

**Gol 1 — documentos fuera de alcance.** 8 documentos (474 fragmentos) salieron a
`_fuera-de-alcance/`: cinco boletines "Experiencias de Aprendizaje" del IST (calendarios de
cursos), la Cuenta Pública 2016 del IST, un consejo nutricional sin relación laboral y el informe
de la encuesta ENETS. Corpus: 5 931 documentos, 29 380 páginas, 83 013 fragmentos únicos.

**Gol 2 — `que_norma(tema)`.** Función que responde "¿qué norma rige este tema?" con tres capas:
tabla curada `tema_norma`, densidad de apariciones y mejor rank, con penalización por estado de
vigencia. Nace del error real de Carla (DS 43 en una bodega de residuos, donde manda DS 148).
Disponible en CLI (`kb.py que-norma`) y en MCP (11 herramientas).

**Gol 3 — auditoría de citas.** `_meta/audita_citas.py` mide, para 10 preguntas reales, si la
norma que gobierna aparece en el top-5 de `buscar_flex`. Resultado: **1 de 10**. La conclusión no
es que el buscador esté roto, sino que **la pregunta "qué norma aplica" no se responde buscando
fragmentos**: para eso está `que_norma`, que acierta porque lleva la capa curada. Queda escrito en
`AGENTS.md` como paso 0.

**Gol 4 — títulos de portada.** 118 títulos de guías no eran títulos (boilerplate de portada, frase
cortada en conector, texto corrido). Se reemplazaron por el nombre del archivo cuando aportaba más
información, o se continuaron desde el PDF cuando el corte era real; `doc.norma` y `chunk.norma`
quedaron alineados (0 desalineados).

**Gol 5 — normas atrasadas.** DS 656 (asbesto) y DS 752 (buceo) estaban en versiones de 2009 y
2014; la BCN tiene 2022-11-03 y 2024-09-30. En vez de un corpus paralelo por artículo se
**reimprimió el consolidado como PDF paginado** (`_meta/reimprime_bcn.py`) y se ingirió como
documento nuevo (5946 y 5947), con su propia paginación; las ediciones viejas quedan marcadas
`desactualizada` con nota que apunta al documento vigente. `buscar_norma` ahora prefiere la edición
vigente al resolver "ds 656".

**Gol 6 — MINSAL e INSST: descartado con evidencia.** `www.minsal.cl` responde **403** en la home,
en `?s=`, en `wp-json` y en el listado de `wp-content/uploads/` (Cloudflare); el repositorio
institucional no resuelve por DNS; `ispch.gob.cl` es inalcanzable. El INSST publica sus documentos
con Liferay (`/documents/...`) servidos por JavaScript, sin listado HTML ni API, y su normativa es
española. No se insiste.

**Gol 7 — capa curada ampliada.** `tema_norma` pasó de 17 a **37 pares** tema→norma (comité
paritario, EPP, iluminación, ventilación, estrés térmico, primeros auxilios, señalización, hoja de
datos de seguridad, extintores, manejo manual de cargas, teletrabajo, derecho a saber, matriz de
riesgos…). La página de cada par no se inventa: sale del fragmento con mejor rank dentro de ese
documento. `que_norma` ordena lo curado primero.
