#!/usr/bin/env python3
"""Núcleo de consulta de la biblioteca (HTTP a Neon, sin dependencias obligatorias).

Uso como CLI:
  python3 kb.py buscar "prexor ruido" [-n 8] [--cat 03-] [--vec]
  python3 kb.py fragmento 5028
  python3 kb.py contexto 5028 --radio 2
  python3 kb.py documento 53
  python3 kb.py documentos [--cat 05-]
  python3 kb.py articulo "Ley 16.744" 66
"""
import argparse, json, os, re, sys, urllib.request

DSN = os.environ.get('KB_DSN') or os.environ.get('NEON_DSN') or ''
HOST_OVERRIDE = os.environ.get('KB_HOST')
USE_VEC = os.environ.get('KB_VEC', '1') not in ('0', 'false', 'no')

def _host():
    if HOST_OVERRIDE:
        return HOST_OVERRIDE
    h = DSN.split('@', 1)[1].split('/')[0].split('?')[0]
    return 'https://' + h + '/sql'

def sql(q, params=None, timeout=45):
    if not DSN:
        raise SystemExit('falta KB_DSN (cadena de conexión postgres://...)')
    body = json.dumps({'query': q, 'params': params or []}).encode()
    req = urllib.request.Request(_host(), data=body, headers={
        'Content-Type': 'application/json', 'Neon-Connection-String': DSN})
    try:
        j = json.load(urllib.request.urlopen(req, timeout=timeout))
    except urllib.error.HTTPError as e:
        raise SystemExit('error SQL: ' + e.read().decode()[:300])
    if j.get('message'):
        raise SystemExit('error SQL: ' + j['message'])
    return j['rows']

# ---------- embeddings (opcional) ----------
_model = None
def _embed(texts):
    global _model
    if _model is None:
        from fastembed import TextEmbedding
        _model = TextEmbedding(model_name=os.environ.get(
            'KB_EMB_MODEL', 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'))
    return [list(map(float, v)) for v in _model.embed(texts)]

def _vlit(vec):
    return "'[" + ",".join('%.6f' % x for x in vec) + "]'::vector"

# ---------- operaciones ----------
def _log(q, n, nsalida, via, cat, ms, origen='cli'):
    """Telemetría best-effort: nunca rompe la consulta."""
    try:
        sql("select registrar_consulta($1,$2,$3,$4,$5,$6,$7)",
            [q, n, nsalida, via, cat, ms, origen], timeout=8)
    except Exception:
        pass

def buscar(q, n=8, cat=None, origen='cli'):
    """Léxica flexible primero (mide mejor en preguntas largas) y el vector como relleno."""
    import time
    t0 = time.time()
    # preguntas largas -> léxica flexible (IDF + frase); consultas de 1-3 palabras -> vector primero
    largo = len((q or '').split()) >= 4
    rows, via = [], 'flex'
    # 0) ¿la consulta nombra una norma? ("ley 16.744", "ds 594", "nch 1916") -> sus fragmentos primero
    try:
        directo = sql("select chunk_id, doc_id, norma, tipo, anio, archivo, page, section, texto, "
                      "round(rank::numeric,6)::text as score, via as origen "
                      "from buscar_norma($1, %d, $2)" % min(n, 3), [q, cat])
        if directo:
            rows, via = directo, 'norma'
    except Exception as e:
        print('aviso: resolver de norma no disponible (%s)' % str(e)[:60], file=sys.stderr)
    if len(rows) < n and largo:
        try:
            extra = sql("select chunk_id, doc_id, norma, tipo, anio, archivo, page, section, texto, "
                        "round(rank::numeric,6)::text as score, via as origen "
                        "from buscar_flex($1, $2, $3)", [q, n * 2, cat])
            vistos = {r['chunk_id'] for r in rows}
            relleno = [r for r in extra if r['chunk_id'] not in vistos][:n - len(rows)]
            if relleno:
                rows = rows + relleno
                via = 'norma+flex' if via == 'norma' else 'flex'
        except Exception as e:
            print('aviso: léxica flexible no disponible (%s)' % str(e)[:60], file=sys.stderr)
    if not rows:
        via = 'hibrido'
    # 1) vector, si hay modelo
    if len(rows) < n and USE_VEC:
        try:
            v = _vlit(_embed([q])[0])
            extra = sql("select chunk_id, doc_id, norma, tipo, anio, archivo, page, section, texto, "
                        "round(score::numeric,6)::text as score, origen "
                        "from buscar_hibrido($1, %s, $2, $3)" % v, [q, n * 2, cat])
            vistos = {r['chunk_id'] for r in rows}
            relleno = [r for r in extra if r['chunk_id'] not in vistos][:n - len(rows)]
            if relleno:
                rows = rows + relleno
                via = 'flex+vec' if via == 'flex' else 'hibrido'
        except Exception as e:
            print('aviso: híbrida no disponible (%s)' % str(e)[:60], file=sys.stderr)
    # 2) relleno léxico SIEMPRE (sin modelo también: "ley 16.744" con 3 pal_abras
    #    antes devolvía 0 filas aunque buscar_flex tuviera 5)
    if len(rows) < n:
        try:
            extra = sql("select chunk_id, doc_id, norma, tipo, anio, archivo, page, section, texto, "
                        "round(rank::numeric,6)::text as score, via as origen "
                        "from buscar_flex($1, $2, $3)", [q, n * 2, cat])
            vistos = {r['chunk_id'] for r in rows}
            relleno = [r for r in extra if r['chunk_id'] not in vistos][:n - len(rows)]
            if relleno:
                rows = rows + relleno
                if via == 'hibrido':
                    via = 'hibrido+flex' if USE_VEC else 'flex'
                elif via == 'norma':
                    via = 'norma+flex'
        except Exception as e:
            print('aviso: léxica flexible no disponible (%s)' % str(e)[:60], file=sys.stderr)
    _log(q, n, len(rows), via, cat, int((time.time() - t0) * 1000), origen)
    return rows

def fragmento(cid):
    return sql("select * from fragmento($1)", [cid])

def contexto(cid, radio=1):
    return sql("select * from contexto($1, $2)", [cid, radio])

def documento(did):
    return sql("select * from documento($1)", [did])

def documentos(cat=None):
    rows = sql("select * from documentos()")
    return [r for r in rows if not cat or str(r.get('categoria', '')).startswith(cat)]

def articulo(norma, art, n=10):
    return sql("select * from articulo($1, $2, $3)", [norma, art, n])

def cita_ok(norma, art):
    """¿Existe ese artículo en esa norma? Devuelve páginas donde aparece."""
    return sql("select * from cita_ok($1, $2)", [norma, art])

def vigencia(did):
    return sql("select * from vigencia_doc($1)", [did])

def revocaciones(did):
    """Aristas de revocación: las que este dictamen produce y las que lo alcanzan."""
    return sql("select * from revocaciones($1)", [did])

def vigencia_resumen():
    return sql("select * from vigencia_resumen()")

def _attach_vig(rows):
    """Añade estado de vigencia a filas de búsqueda (una consulta por documento)."""
    ids = sorted({int(r['doc_id']) for r in rows if r.get('doc_id')})
    if not ids: return rows
    q = ("select doc_id, estado, nota from vigencia where doc_id in (%s)"
         % ','.join(str(i) for i in ids))
    try:
        v = {int(x['doc_id']): x for x in sql(q)}
    except Exception:
        v = {}
    for r in rows:
        e = v.get(int(r.get('doc_id') or 0))
        r['estado_vigencia'] = e['estado'] if e else None
        r['vigencia_nota'] = e['nota'] if e else None
    return rows

def cita(r):
    """Cita legible a partir de una fila de resultado."""
    if isinstance(r, dict) and 'section' in r:
        s = '%s' % r.get('norma')
        if r.get('anio'):
            s += ' (%s)' % r['anio']
        if r.get('tipo') == 'Dictamen DT':
            s += ' — texto completo sin paginación oficial'
        else:
            s += ', p. %s' % r.get('page')
        if r.get('section'):
            s += ', %s' % r['section']
        v = r.get('estado_vigencia')
        if v in ('derogado','desactualizada','no_vigente','reemplazada','sin_verificar'):
            s += '   [%s]' % v.upper()
        return s
    return str(r)


def norma_que_rige(q, cat=None):
    """Para preguntas largas: devuelve la norma que gobierna el tema (que_norma), o None.

    Es un guardarraíl contra citar la norma vecina: la búsqueda libre trae fragmentos densos en la
    frase (una guía, un dictamen) y no siempre la norma que rige. Si no hay capa curada ni
    coincidencia clara, devuelve None y no estorba.
    """
    if len((q or '').split()) < 4:
        return None
    # preguntas sobre el corpus mismo ("¿hay guías?", "¿dónde encuentro los dictámenes?") no son
    # preguntas normativas: el guardarraíl estorbaría
    if re.search(r'\b(hay|tienes|tienen|d[oó]nde (encuentro|est[aá]n?)|en el corpus|'
                 r'qu[eé] documentos|cu[aá]ntos documentos)\b', q, re.I):
        return None
    try:
        rows = sql("select * from que_norma($1, 1, false)", [q], timeout=20)
    except Exception:
        return None
    return rows[0] if rows else None


def que_norma(tema, n=5, incluir_tecnica=False):
    """Qué normas gobiernan un tema (capa curada + densidad + vigencia)."""
    return sql("select * from que_norma($1,$2,$3)", [tema, n, bool(incluir_tecnica)])

def main():
    ap = argparse.ArgumentParser(prog='kb')
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('buscar'); b.add_argument('q'); b.add_argument('-n', type=int, default=8)
    b.add_argument('--cat'); b.add_argument('--vec', action='store_true'); b.add_argument('--json', action='store_true')
    f = sub.add_parser('fragmento'); f.add_argument('id', type=int)
    c = sub.add_parser('contexto'); c.add_argument('id', type=int); c.add_argument('--radio', type=int, default=1)
    d = sub.add_parser('documento'); d.add_argument('id', type=int)
    ds = sub.add_parser('documentos'); ds.add_argument('--cat')
    a = sub.add_parser('articulo'); a.add_argument('norma'); a.add_argument('art'); a.add_argument('-n', type=int, default=5)
    v = sub.add_parser('vigencia'); v.add_argument('id', type=int)
    r = sub.add_parser('revoca'); r.add_argument('id', type=int)
    ck = sub.add_parser('cita'); ck.add_argument('norma'); ck.add_argument('art')
    qn = sub.add_parser('que-norma'); qn.add_argument('tema'); qn.add_argument('-n', type=int, default=5)
    qn.add_argument('--tecnica', action='store_true')
    sub.add_parser('vigencia-resumen')
    args = ap.parse_args()
    if args.cmd == 'buscar':
        rows = _attach_vig(buscar(args.q, args.n, args.cat))
        regla = norma_que_rige(args.q)
        if args.json:
            print(json.dumps({'norma_que_rige': regla, 'fragmentos': rows}, ensure_ascii=False, indent=1)); return
        if regla:
            extra = (' — ' + regla['nota']) if regla.get('nota') else ''
            pag = (' — p.%s' % regla['pagina_clave']) if regla.get('pagina_clave') else ''
            print('N O R M A   Q U E   R I G E: %s (%s)%s%s\n' % (
                regla['norma'], (regla.get('tipo') or '').lower(), extra, pag))
        for r in rows:
            print('— ' + cita(r) + '   [chunk %s]' % r['chunk_id'])
            print('  ' + ' '.join((r['texto'] or '').split())[:400] + '\n')
    elif args.cmd == 'cita':
        for r in cita_ok(args.norma, args.art):
            print('%s (doc %s): %s — páginas %s' % (r['norma'], r['doc_id'],
                  'EXISTE' if r['existe'] else 'NO EXISTE', r['paginas'] or '[]'))
    elif args.cmd == 'fragmento':
        for r in fragmento(args.id): print(json.dumps(r, ensure_ascii=False, indent=1))
    elif args.cmd == 'contexto':
        for r in contexto(args.id, args.radio):
            print('p.%s %s [%s]\n  %s\n' % (r['page'], r.get('section') or '', r['chunk_id'],
                  ' '.join((r['texto'] or '').split())[:700]))
    elif args.cmd == 'documento':
        rows = documento(args.id)
        try:
            vv = vigencia(args.id)
            if vv: rows[0].update({'estado_vigencia': vv[0]['estado'], 'vigencia_nota': vv[0]['detalle']})
        except Exception: pass
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    elif args.cmd == 'documentos':
        for r in documentos(args.cat):
            print('%3s  %-52s %-22s %3s pág  %s' % (r['doc_id'], str(r['norma'])[:52], r['tipo'], r['paginas'], r['archivo']))
    elif args.cmd == 'que-norma':
        for r in que_norma(args.tema, args.n, args.tecnica):
            marca = ' [curada: p.%s]' % r['pagina_clave'] if r.get('curado') else ''
            estado = ('  [%s]' % str(r['estado_vigencia']).upper()) if r.get('estado_vigencia') in (
                'derogado', 'desactualizada', 'no_vigente', 'reemplazada', 'sin_verificar') else ''
            print('%s %s (%s)%s%s' % (r['norma'], '(%s)' % r['anio'] if r['anio'] else '', r['tipo'],
                                      marca, estado))
            if r.get('nota'):
                print('   ' + r['nota'])
    elif args.cmd == 'vigencia':
        for r in vigencia(args.id): print(json.dumps(r, ensure_ascii=False, indent=1))
    elif args.cmd == 'revoca':
        rows = revocaciones(args.id)
        if not rows:
            print('sin revocaciones registradas para el documento %s' % args.id); return
        for r in rows:
            destino = r['norma'] or r['cita']
            print('%-20s %s%s%s' % (r['direccion'], destino,
                  ' (%s)' % r['anio'] if r['anio'] else '',
                  '  [%s]' % r['alcance'] if r['alcance'] and r['alcance'] != 'total' else ''))
            if not r['en_corpus']:
                print('   el texto de ese dictamen no está en el corpus')
    elif args.cmd == 'vigencia-resumen':
        for r in vigencia_resumen():
            print('%-16s %-13s %4s' % (r['estado'], r['ambito'], r['n']))
    elif args.cmd == 'articulo':
        for r in articulo(args.norma, args.art, args.n):
            print('— %s, p.%s, %s\n  %s\n' % (r['norma'], r['page'], r['section'], ' '.join((r['texto'] or '').split())[:600]))

if __name__ == '__main__':
    main()
