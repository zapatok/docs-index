# Instrucciones para agentes IA

Esta carpeta es una **biblioteca verificable** de normativa chilena de prevención de riesgos:
5.937 documentos (1.254 normas, guías y fichas técnicas + 4.683 dictámenes DT), 29.585 páginas, 83.438 fragmentos con norma, página o número, y el
estado de vigencia de cada documento.
La consulta es de solo lectura y no requiere permisos especiales.

## Regla de oro

**Nunca respondas una pregunta normativa de memoria.** Busca, lee el fragmento, y cita
`norma + página + artículo`. Si la base no lo tiene, dilo: no completes con conocimiento general
sin marcarlo como tal. Los **dictámenes DT** se citan por número, no por página
(`Dictamen ORD. N°593/36`): no inventes una página que la fuente no tiene.

## Flujo recomendado (4 pasos)

> Si tu cliente puede elegir la función: `buscar_flex` para preguntas completas (no devuelve
> vacío), `buscar` para palabras clave. El sitio publicado usa `buscar`, que no cambia.

1. `buscar` con la pregunta en lenguaje natural (`"plazo para denunciar un accidente"`,
   `"sílice exposición"`, `"comité paritario obligación"`). Usa 8 fragmentos; si el tema es
   amplio, pide 15.
2. Si el fragmento está cortado, `contexto(chunk_id, radio=1..2)` para leer la página contigua, o
   `fragmento(chunk_id)` para el texto completo del trozo.
3. Si necesitas el artículo exacto, `articulo(norma, art)`. Los identificadores de norma son los que
   devuelve `documentos()` (`"Ley 16.744"`, `"DS 40"`, `"DFL 1"`, `"NCh 1411"`, …).
4. Redacta citando `citar(chunk_ids)`. Formato esperado: `Ley 16.744 (1968), p. 24, Art. 66`.
5. **Verifica la vigencia antes de afirmar.** `vigencia(doc_id)` devuelve `estado`, `derogado_por`,
   `fecha_derogacion`, la fuente y la fecha de consulta. Si el estado no es `vigente`, la cita debe
   declararlo:

   | estado | cómo se cita |
   |---|---|
   | `vigente` | normal |
   | `derogado` | "derogado por <norma> el <fecha>": no es exigible |
   | `desactualizada` | "según la edición del corpus (fecha); la BCN tiene una versión posterior" |
   | `reemplazada` / `no_vigente` | NCh sin vigencia comercial: nombra la edición nueva |
   | `sin_verificar` | dilo: el estado no se pudo confirmar |
   | `no_aplica` | guía, protocolo o compendio: criterio técnico, no obligación |

   `buscar` ya trae `estado_vigencia` en cada resultado; `citar` añade la etiqueta cuando el estado
   es problemático. Si necesitas el filtro en SQL: `buscar_v`, `documento_v`, `vigencia_doc`,
   `vigencia_resumen`. El método completo está en `VIGENCIA.md`.

## Qué hay dentro

| categoría | documentos | fragmentos | contenido |
|---|---|---|---|
| `01-marco-legal` | 6 | 1.383 | Ley 16.744, DFL 1, Ley 20.123, Ley 21.561… |
| `02-reglamentos` | 14 | 2.623 | DS 40, DS 44, DS 54, DS 594, DS 18… |
| `03-protocolos-minsal` | 46 | 2.029 | PREXOR, sílice, TMERT, psicosocial, asbesto, plaguicidas, citostáticos, metales, UV, hipobaria/hiperbaria, dermatitis, voz, fiebre Q, gripe aviar |
| `04-guias-tecnicas` | 2 | 66 | guías de implementación |
| `05-suseso` | 6 | 4.331 | compendio de normativa SUSESO |
| `06-normas-nch` | 94 | 3.317 | NCh de seguridad y ergonomía |

## Límites y trampas conocidas

- **OCR**: 11 documentos (293 páginas) se leyeron con OCR; `documento(id)` los marca
  `extraido='ocr'`. Pueden fallar cifras o nombres propios: si un dato crítico viene de uno de
  esos, verifica en el PDF antes de afirmarlo.
- **Artículos**: `section` se llena cuando el PDF trae `Art. N` explícito; en los documentos con
  formato de numeral (`1. TÍTULO`) la sección es el encabezado, no el artículo.
- **Duplicados**: el protocolo de sílice está como dos archivos con el mismo texto (852 fragmentos
  repetidos). Si dos resultados son idénticos, quédate con uno.
- **Búsqueda híbrida**: requiere el modelo de embeddings en el cliente. Sin él, la léxica ya
  resuelve bien términos técnicos chilenos (`prexor`, `tmert`, `susESO`).
- Una consulta = 8 s máximo. No hagas barridos masivos: para explorar un tema usa `buscar` con
  `n=15` y filtra por categoría.

## Entrega a terceros

Todo lo necesario está en este repositorio:

- `index.html` — buscador web (léxico, sin dependencias, con filtros y "copiar cita").
- `API.md` — contrato de la API (HTTP+SQL, MCP, CLI).
- `tools/kb.py` — cliente y CLI.
- `tools/kb_mcp.py` — servidor MCP (7 herramientas).
- `data/` (release) — `chunks.jsonl` con todos los fragmentos, `docs.jsonl`, `catalogo.csv`,
  `biblioteca.db` (SQLite con FTS5) y `emb.npy` (embeddings 384d) para uso offline.

## Actualización 2026-11-16

- La jerga chilena ya está resuelta en el servidor: `buscar("cphs")` trae el
  Compendio Libro IV sin que tengas que escribir "comité paritario". No expandas
  a mano.
- Los duplicados exactos (193 fragmentos) están marcados y excluidos.
- `fragmentos_doc(doc_id)` lista todo un documento; úsalo antes de pedir el PDF.
- Categoría `07-` = jurisprudencia (por ahora seis circulares de SUSESO; los
  dictámenes de la DT no se pudieron descargar desde este entorno).
- Los PDF están en el release `pdfs-v1`; arma el enlace con el nombre del
  archivo y `#page=N` cuando el usuario quiera ver la fuente.
