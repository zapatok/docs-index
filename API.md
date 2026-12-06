# API de la biblioteca de prevención

Base documental: **5.931 documentos** = **1.248 normas, guías y fichas técnicas** (leyes, DFL, decretos, resoluciones,
protocolos MINSAL, guías técnicas de ACHS/ISL/IST, compendio y circulares SUSESO, normas NCh; **24.679 páginas**) + **4.683 dictámenes de la Dirección del Trabajo** (1995-2026, citados por número, 1 página cada uno): **29.380 páginas** en total.
**83.013 fragmentos únicos** (85.492 con los duplicados marcados) indexados con norma, página y artículo.

Cada documento trae además su **estado de vigencia** verificado contra la BCN (normas legales) o el
catálogo del INN (normas NCh), con fuente y fecha de consulta. Ver `VIGENCIA.md`.

Tres formas de consultarla, de la más simple a la más potente.

---

## 1. HTTP + SQL (sin instalar nada)

Endpoint: `POST https://<host>/sql` — es el driver HTTP de Neon.
Cabecera obligatoria: `Neon-Connection-String: <dsn del rol web_ro>`

```bash
DSN='postgresql://web_ro:...@<host>/neondb?sslmode=require'

curl -s "https://<host>/sql" \
  -H "Content-Type: application/json" \
  -H "Neon-Connection-String: $DSN" \
  -d '{"query":"select * from buscar_cat($1, $2, null)","params":["prexor ruido", 5]}'
```

Respuesta: `{"rows":[{"chunk_id":"5028","norma":"...","page":"30","section":"...","texto":"..."}], ...}`.
Los valores vienen **como texto** (driver HTTP), no como números. CORS abierto: se puede llamar
desde un navegador o desde un agente sin backend propio.

### Funciones disponibles (todas `execute` para `web_ro`)

| función | qué hace |
|---|---|
| `documentos()` | lista los 5.931 documentos con páginas y nº de fragmentos |
| `revocaciones(doc_id)` | aristas de revocación entre dictámenes (las que produce y las que lo alcanzan) |
| `documento(id)` | ficha: norma, tipo, año, materia, categoría, páginas, si vino de OCR |
| `fragmento(chunk_id)` | texto completo de un fragmento + metadatos |
| `contexto(chunk_id, radio)` | fragmentos vecinos (±N páginas del mismo documento) |
| `buscar_cat(q, n, categoria)` | búsqueda léxica (tsvector español + bm25) con filtro de carpeta |
| `buscar_vec(vector, n, categoria)` | búsqueda semántica (pgvector, coseno) |
| `buscar_hibrido(q, vector, n, categoria, w_lex)` | fusión RRF de léxica + vectorial; devuelve `origen` |
| `articulo(norma, art, n)` | artículo exacto: `articulo('Ley 16.744','66')` |
| `fragmentos_doc(doc_id, n)` | todos los fragmentos de un documento en orden, con página y artículo (para leer una norma completa) |
| `vigencia_doc(id)` | estado de vigencia: `estado`, `detalle`, `fuente`, `fuente_url`, `consultado`, `id_norma_bcn` |
| `vigencia_resumen()` | conteo de documentos por estado y ámbito |
| `buscar_v(q, n, categoria)` | igual que `buscar_cat` + `estado_vigencia` y `vigencia_nota` |
| `documento_v(id)` | igual que `documento` + `estado_vigencia`, `vigencia_nota`, `id_norma_bcn` |

Categorías para el filtro: `01-marco-legal`, `02-reglamentos`, `03-protocolos-minsal`,
`04-guias-tecnicas`, `05-suseso`, `06-normas-nch`.

### Ejemplos

```sql
-- artículo exacto
select * from articulo('Ley 16.744', '66', 5);

-- búsqueda con filtro por protocolo
select chunk_id, norma, page, section, left(texto, 200)
from buscar_cat('sílice exposición', 8, '03-protocolos-minsal');

-- vecinos de un fragmento (leer el artículo completo)
select * from contexto(5028, 2);

-- qué está derogado o desactualizado
select doc_id, estado, derogado_por, fecha_derogacion
from vigencia where estado in ('derogado','desactualizada') order by doc_id;

-- búsqueda que ya trae el estado de vigencia del documento
select norma, page, section, estado_vigencia, left(texto, 160)
from buscar_v('tmert', 5);
```

### Regla de citación

Toda respuesta debe poder auditarse: `(Norma, año, p. N, Art. X)` **y**, si el estado no es
`vigente`, la etiqueta correspondiente (`[DEROGADO por Decreto 44]`, `[DESACTUALIZADA: BCN 2022-11-03]`,
`[SIN_VERIFICAR]`). Un fragmento de una norma derogada no es una obligación vigente, aunque el texto
esté completo y la página sea exacta.

---

## 2. Servidor MCP (lo que usa un agente IA)

`tools/kb_mcp.py` habla MCP por stdio, sin dependencias obligatorias. Registro en el cliente:

```json
{
  "mcpServers": {
    "biblioteca-prevencion": {
      "command": "python3",
      "args": ["/ruta/a/tools/kb_mcp.py"],
      "env": { "KB_DSN": "postgresql://web_ro:...@<host>/neondb?sslmode=require" }
    }
  }
}
```

Herramientas: `buscar`, `fragmento`, `contexto`, `documento`, `documentos`, `articulo`, `vigencia`,
`vigencia_resumen`, `citar`.

- `buscar` es híbrida si el cliente tiene `fastembed` instalado (`pip install fastembed`);
  si no, cae a léxica y avisa por stderr. El modelo es
  `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 dimensiones, CPU).
- Cada resultado trae `chunk_id`, `doc_id`, `cita`, `norma`, `pagina`, `seccion`, `estado_vigencia`,
  `vigencia_nota` y `texto`.
- `citar` convierte ids en citas listas: `Ley 16.744 (1968), p. 24, Art. 66`.

---

## 3. CLI (para humanos y para scripts)

```bash
export KB_DSN='postgresql://web_ro:...@<host>/neondb?sslmode=require'
python3 tools/kb.py buscar "plazo para denunciar un accidente" -n 5
python3 tools/kb.py articulo "Ley 16.744" 66
python3 tools/kb.py contexto 5028 --radio 2
python3 tools/kb.py documentos --cat 05-
```

`KB_VEC=0` fuerza solo léxica (útil si no hay modelo descargado).

---

## Reglas de uso

- **Solo lectura.** El rol `web_ro` no puede escribir: `delete from chunk` → `42501`. No hace falta
  pedir permiso para consultar; tampoco se puede romper nada.
- **Cita siempre** norma + página + artículo. El valor de esta base es que cada respuesta se puede
  verificar abriendo el PDF original en la página indicada.
- **No inventes artículos.** Si `articulo()` no devuelve nada, el artículo no está en la base:
  usa `buscar_cat` y lee el fragmento antes de afirmar.
- 11 documentos entraron por OCR (293 páginas): pueden tener errores de reconocimiento en números
  y nombres propios. `documento(id)` marca `extraido = 'ocr'`.
- Límites: 8 s por consulta (`statement_timeout`), sin cuota de peticiones. Uso razonable: decenas
  de consultas por minuto.

## Actualización 2026-11-16

**Regla de transporte.** El endpoint HTTP de Neon solo acepta
`Content-Type: text/plain` desde el navegador: su preflight CORS no incluye
`content-type` en `access-control-allow-headers`, así que con
`application/json` el navegador corta con `Failed to fetch`. El cuerpo sigue
siendo JSON.

### Funciones nuevas

| Función | Devuelve |
|---|---|
| `buscar(q,n,cat)` | léxica **con expansión de jerga** (usa `qexpand`) |
| `buscar_q(q,n,cat)` | igual que `buscar`, nombre histórico |
| `buscar_cat(q,n,cat)` | léxica sin expansión |
| `buscar_vec(vec,n,cat)` | semántica pura (`emb <=> vec`) |
| `buscar_hibrido(q,vec,n,cat,w)` | RRF léxico+vector, con `origen` |
| `articulo(norma,art,n)` | artículo exacto (`section = 'Art. '||art`) |
| `fragmentos_doc(doc_id)` | todos los fragmentos de un documento |
| `qexpand(q)` | la `tsquery` expandida, para depurar |

Todas excluyen duplicados (`dup_of is null`) y respetan `p_cat` como prefijo de
`archivo` (`'03-'` = protocolos MINSAL).

### Dictámenes de la Dirección del Trabajo (`07-jurisprudencia`)

Los dictámenes DT no son PDF: son páginas HTML de dt.gob.cl, sin paginación oficial. Por eso:

- `archivo` es una **URL absoluta** (`https://www.dt.gob.cl/legislacion/1624/w3-article-NNNNNN.html`)
  y el visor la abre tal cual.
- No se citan por página: la cita válida es `Dictamen ORD. N°593/36 (2026)`.
  `buscar` devuelve `page = 1` por compatibilidad, pero `cita()` y el visor omiten la página.
- `materia` = `ACTUACIÓN · MATERIAS`, tal como los publica la DT.
- En `vigencia`, `ambito = 'jurisprudencia'`: estado `vigente` salvo que un dictamen posterior
  lo deje sin efecto; la columna `nota` registra a qué doctrina reemplaza el propio dictamen
  (`revoca: deja sin efecto …`).

### Preguntas en lenguaje natural: `buscar_flex`

`buscar` y `buscar_cat` exigen **todas** las palabras (AND). Con una pregunta real
—`"cuánto tiempo puede estar un trabajador expuesto a 84 dB en una jornada de 8 horas"`—
eso genera `'cuant' & 'tiemp' & 'pued' & 'trabaj' & 'expuest' & '84' & 'db'` y devuelve
**cero filas**. Por eso existe:

| Función | Qué hace |
|---|---|
| `buscar_flex(q,n,cat)` | mismas columnas que `buscar` + `via` (`and` / `or`). Primero intenta el AND; arma además una bolsa OR ponderada por IDF (`term_df`) con bonus de frase (`<->`), y ordena todo junto por cobertura. |

Medido sobre 18 preguntas reales (2026-12-06, corpus de 19.727 fragmentos; hoy el corpus es 4× mayor y la latencia se mantiene en ~0,8 s tras la poda de términos por df): `buscar_cat`
devolvía 0 filas en 10 de 18 y acertaba la norma en el top-5 en 3; `buscar_flex` no devuelve
vacío en ninguna y acierta en 14. Latencia media **~0,8 s** con caché tibia y ~1,1 s en frío
(frente a ~0,5 s del AND puro). La versión anterior, que rankeaba la bolsa OR completa, tardaba
~3,6 s y moría contra el `statement_timeout` de 8 s del rol de lectura: ahora el tier OR se
limita a los términos selectivos (df ≤ 15 % del corpus), porque `trabaj` está en el 70 % de los
fragmentos y rankearlo no aportaba nada.

**Regla práctica:** si el agente puede elegir, `buscar_flex` para preguntas; `buscar`/`buscar_cat`
para palabras clave y para el sitio publicado (que no cambia).

### Antes de citar: `buscar_norma` y `cita_ok`

Dos guardarraíles contra el error más caro de un oráculo: citar con página exacta una
norma que no corresponde al caso.

| Función | Qué hace |
|---|---|
| `buscar_norma(q,n,cat)` | Si la consulta **nombra** una norma (`ley 16.744`, `ds 594`, `nch 1916`, `circular 3938`, `dictamen 1916`), devuelve primero los fragmentos de ese documento. Exige palabra de familia + número: un `8` suelto en una pregunta no se convierte en norma. |
| `cita_ok(norma, art)` | `(doc_id, norma, paginas, existe)`: si el artículo **existe literalmente** en esa norma y en qué páginas. `cita_ok('DS 594','999')` → `existe=false`. |

`tools/kb.py buscar` ya usa `buscar_norma` como primer paso (etiqueta `via='norma'`), así que
una consulta como `ley 16.744` devuelve la ley, no un dictamen que la menciona.

**Regla de redacción (para el prompt del agente):** cita solo normas que aparezcan en los
fragmentos recuperados **y** cuyo artículo pase `cita_ok`. Si el tema es específico
—residuos peligrosos → DS 148; sustancias peligrosas → DS 43—, no agregues la norma vecina por
asociación: o está en el fragmento, o se declara fuera de alcance.

### Antes de buscar fragmentos: `que_norma(tema)`

Cuando la pregunta es "¿qué norma aplica a X?", la primera llamada no debería ser `buscar`.
La función curada responde con las normas candidatas, su estado de vigencia, la página donde
empieza el tratamiento y una nota que explica por qué:

```sql
select * from que_norma('residuos peligrosos', 3);
-- DS 148 (2003) · Decreto supremo · vigente · p.1 · "DS 148 Título IV: residuos peligrosos (no DS 43)"
-- NCh 382:2021 · Norma chilena · vigente
```

Existe para un error real: un agente citó **DS 43** (sustancias peligrosas) en una bodega de
**residuos peligrosos**, donde manda **DS 148 Título IV**. Regla: si `que_norma` devuelve una norma
con `curado = true`, esa es la que se cita; el resto son candidatas a contraste. La capa curada vive
en la tabla `tema_norma` (17 pares tema→norma, ampliable).

### Guardarraíl en `buscar`: `norma_que_rige`

Toda consulta de cuatro palabras o más devuelve, además de los fragmentos, una clave
`norma_que_rige` con la norma que gobierna el tema (la misma capa curada de `que_norma`). Es la
respuesta al error real de una prevencionista que citó el DS 43 en una bodega de residuos
peligrosos, donde manda el DS 148: la búsqueda libre devuelve fragmentos densos en la frase (una
guía, un dictamen) y no siempre la norma aplicable.

Ejemplo medido: `buscar "qué normativa aplica a una bodega de residuos peligrosos"` →
`norma_que_rige = DS 148, Título IV (residuos peligrosos, no DS 43), p.1`, con los fragmentos
habituales debajo. Si no hay coincidencia curada, el campo viene `null` y no estorba.

Regla para el agente: **si `norma_que_rige` viene con valor, la respuesta cita esa norma**; los
fragmentos sirven para el artículo y la página.

### Ajuste de ranking por tipo de documento (v7)

El corpus creció a 83.013 fragmentos y las 922 guías empezaron a desplazar a las normas en
`buscar_flex`: el hit@5 con gold estricto cayó a 9/18. Se añadió un prior por `tipo` (+1,8 Ley,
DFL y decreto supremo; +0,9 NCh; −0,8 guía; −1,0 ficha; −0,8 dictamen) y **volvió a 13/18** sin
cambiar la latencia (~1,2 s). Medición reproducible: `python3 _meta/eval_busqueda.py`.
Recuerda que el gold de las 18 preguntas es una norma esperada: sirve para comparar versiones,
no como verdad absoluta.

### Ediciones vigentes y reimpresiones

Dos normas llegan reimpresas desde LeyChile porque el PDF original estaba atrasado: **DS 656**
(asbesto, versión 2022-11-03, doc 5946) y **DS 752** (buceo, versión 2024-09-30, doc 5947). Su
`norma` lo dice en el nombre ("DS 656 — texto vigente LeyChile 2022-11-03"); las ediciones viejas
siguen en el corpus marcadas `desactualizada` con una nota que apunta al documento nuevo.
`buscar_norma` resuelve a la edición vigente; si necesitas la histórica, pide el `doc_id`.

### Documentos técnicos (no normas)

Las 922 guías, fichas y manuales de ACHS, ISL e IST entraron a `vigencia` con
`estado='documento_tecnico'`: no son normas, no tienen registro en el catálogo del INN y se citan
como documento técnico de un organismo, nunca como exigencia legal. `buscar` los devuelve sin
etiqueta (a diferencia de `derogado` o `desactualizada`) y `buscar_cat(..., '04-guias-tecnicas')`
los aísla.

### Telemetría de consultas

`registrar_consulta(q, n, nsalida, via, cat, ms, origen)` inserta en `consulta_log`.
`consultas_resumen(dias)` devuelve las consultas **vacías** y las **repetidas** del período,
que es la lista de trabajo para ampliar `syn` con datos y no a ojo.

`web_ro` **no** tiene privilegios sobre `consulta_log`: solo puede insertar a través de
`registrar_consulta` (`security definer`). Un `select` directo devuelve `42501`.

### Tesauro

Tabla `syn(term, exps)`, 92 términos con raíces en español
(`ts_lexize('spanish_stem', …)`). Ejemplos: `prexor → ruido, sonido,
audiometría`, `cphs → comité, paritario, higiene, seguridad`, `planesi → sílice,
polvo, neumoconiosis`, `oal → mutual, organismo administrador`. Se edita con
`insert into syn values ('jerga', array['raiz1','raiz2']) on conflict (term) do update set exps=excluded.exps`.

### Permisos

`web_ro` necesita `select` sobre `syn` porque `qexpand` la lee; además
`qexpand` y `buscar` están como `security definer` para que el rol no dependa de
permisos intermedios.
