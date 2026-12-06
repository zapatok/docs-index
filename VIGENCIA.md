# Vigencia normativa — cómo se verifica y cómo se cita

Esta biblioteca no solo responde "qué dice la norma": cada documento lleva pegado su **estado de
vigencia**, con la fuente y la fecha en que se consultó. Sin eso, un agente puede citar con página
exacta algo que ya no rige y el error es indistinguible de un acierto.

## De dónde sale el dato

| ámbito | fuente | mecanismo |
|---|---|---|
| **Legal** (leyes, DFL, decretos, resoluciones) | Biblioteca del Congreso — `bcn.cl/leychile` | XML por norma: `https://www.bcn.cl/leychile/Consulta/obtxml?opt=7&idNorma=<N>`. Se leen los atributos `fechaVersion` y `derogado`. |
| **Técnica** (normas NCh del INN) | catálogo público `ecommerce.inn.cl` | búsqueda por número, se lee la ficha de la edición exacta (`NCh1252/1:1996`) y su etiqueta `Vigente` / `No Vigente`; si el número tiene una edición más nueva en el catálogo, se registra como `reemplazada`. |
| **No normativa** (guías, protocolos MINSAL, compendios SUSESO, manuales) | clasificación propia | `no_aplica`: son documentos de apoyo, su versión la fija el organismo emisor. No se comparan contra leychile porque no son normas. |

El corpus aporta la **versión del documento**: la página 1 de casi toda impresión de leychile trae
`Fecha Publicación`, `Tipo Versión: Última Versión De : <fecha>`, `Ultima Modificación: <fecha> <norma>`
y `Url Corta`. De ahí se obtiene `version_corpus` y el `idNorma`.

## Estados

| estado | significado | qué debe hacer el agente |
|---|---|---|
| `vigente` | el corpus tiene la versión que la BCN/INN declara vigente | citar normal |
| `derogado` | la norma fue derogada; se registran `derogado_por` y `fecha_derogacion` | **no** citar como exigible; citar el reemplazo |
| `desactualizada` | la norma rige, pero la BCN tiene una versión más nueva que la del PDF | citar aclarando "según la edición del corpus (AAAA-MM-DD)" |
| `reemplazada` | NCh con edición posterior en el catálogo del INN | citar la edición nueva, no esta |
| `no_vigente` | NCh que el INN declara fuera de vigencia | no citar como exigible |
| `sin_verificar` | no se pudo confirmar el estado (búsqueda sin resultados o número inexistente en el catálogo) | citar declarando que el estado no está verificado |
| `no_aplica` | documento de apoyo, no norma | citar como guía, no como obligación |

## Reglas de comparación (para no inventar derogaciones)

- **Derogación**: sale exclusivamente de `derogado` / `Texto derogado` de la BCN. Nunca se deduce
  comparando fechas.
- **Antigüedad**: `fecha_version > version_corpus` → `desactualizada`. Si el corpus es igual o más
  nuevo, `vigente`. El corpus nunca se asume más nuevo que la BCN cuando los datos no cuadran: se
  deja `vigente` y el margen se ve en las columnas de fecha.
- Una NCh con edición posterior en el catálogo no se marca "derogada": la edición vieja puede seguir
  vigente para equipos instalados. Se marca `reemplazada` y se nombra la edición nueva.

## Cómo consultarlo

```bash
export KB_DSN=$(python3 -c "import json;print(json.load(open('_index/cloud.json'))['web_ro_uri'])")

python3 tools/kb.py vigencia 15            # estado de un documento
python3 tools/kb.py vigencia-resumen       # conteo por estado y ámbito
python3 tools/kb.py documento 18           # la ficha ya trae estado_vigencia
python3 tools/kb.py buscar "tmert" -n 3    # cada cita problemática lleva su etiqueta
```

En SQL: `vigencia_doc(id)`, `buscar_v(q, n, categoria)`, `documento_v(id)`, `vigencia_resumen()`.
`buscar` y `documento` se mantuvieron intactas por compatibilidad con el sitio publicado.

## Actualizar la foto de vigencia

Un solo comando hace todo y reporta qué cambió:

```bash
cd /workspace/prevencion
python3 _meta/refresh_vigencia.py           # BCN + INN + recarga + diff
python3 _meta/refresh_vigencia.py --dry     # ver qué cambiaría, sin tocar la tabla
```

Deja `vigencia_cambios.json` (estado/fecha por documento) y `reimprimir.csv` con las normas cuyo
texto vigente avanzó: esas hay que volver a bajar de leychile y re-ingerir, porque la cita es por
página del PDF y el XML de la BCN no tiene páginas.

Paso a paso, si prefieres controlar cada etapa:

```bash
python3 _meta/vigencia_bcn.py               # leychile (36 normas con bloque BCN en el PDF)
python3 _meta/vigencia_nch.py --sleep 0.4   # catálogo INN (232 NCh), caché /tmp/vigencia_nch.json
python3 _meta/vigencia_load.py              # recarga la tabla (5.931 filas; no toca dictámenes)
python3 _meta/export_vigencia.py            # deja vigencia.csv versionado en git
```

`--refresh` en cualquiera de los dos crawlers vuelve a consultar todo ignorando la caché, pero
**fusiona** sobre el archivo existente: nunca borra lo ya resuelto. Sin `--refresh` solo completa
lo pendiente, que es lo barato.

Ninguna consulta se hace en vivo durante una pregunta: la tabla es una **foto** con fecha
(`consultado`). Si la foto tiene más de ~6 meses, conviene refrescarla antes de responder sobre
plazos, límites o exigencias que hayan podido cambiar.

### Detalles que cuestan tiempo (ya resueltos)

- `bcn.cl` exige User-Agent de navegador (sin él, 401) y **falla de forma intermitente**: el mismo
  request puede dar 401 dos veces y 200 a la tercera. Los scripts reintentan con espera creciente.
- La URL corta impresa en el PDF (`https://bcn.cl/2fqv2`) redirige vía `c.bcn.cl`; hay que seguir el
  redirect (`curl -L`) para llegar al `idNorma`.
- El catálogo del INN pagina con `&pagenumber=N` y corta en 6 resultados por página: sin seguir la
  paginación, media biblioteca queda "no encontrada".
- `ecommerce.inn.cl` no tiene API ni JSON: es HTML server-side con tarjetas `div.product-item`.

## Límites conocidos

- **38 documentos quedaron `sin_verificar`** (36 NCh + 2 legales): 19 NCh no aparecen en el catálogo
  con el número buscado (normas retiradas de la venta o con numeración distinta) y el resto son
  ediciones que el catálogo no lista pero cuyo número sí tiene edición posterior. Se declaran como
  tales en vez de suponer.
- Las NCh no están en leychile: su vigencia depende solo del catálogo comercial del INN, que no
  distingue "vigente para diseño nuevo" de "vigente para equipos en servicio".
- El texto del corpus es el del PDF descargado, no el consolidado de la BCN. Cuando el estado es
  `desactualizada`, la página citada puede no coincidir con la versión vigente.
