# Actualización del cerebro: compara el acervo (este repositorio) con lo ya indexado en Supabase y prepara lo nuevo.
# Uso: python3 actualizar.py <lista de rutas indexadas (una por línea)> <carpeta de salida>
# Escribe nuevos_docs.jsonl (filas para cerebro_ingestar), nuevos_emb.jsonl (documento y fragmentos para cerebro-vectores).
import json, os, re, sys, subprocess
raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ya = {l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()}
sal = sys.argv[2]
archivos = subprocess.run(['git', '-C', raiz, '-c', 'core.quotepath=off', 'ls-files', '*.md'], capture_output=True, text=True).stdout.split('\n')
docs = open(os.path.join(sal, 'nuevos_docs.jsonl'), 'w', encoding='utf-8'); embs = open(os.path.join(sal, 'nuevos_emb.jsonl'), 'w', encoding='utf-8')
nd = nf = 0
for rel in archivos:
    if not rel or '/' not in rel or rel.startswith(('herramientas/', '.github/')) or rel in ya: continue
    f = os.path.basename(rel)
    if f == 'README.md' or f.startswith('Índice') or rel.startswith('Práctica administrativa'): continue
    t = open(os.path.join(raiz, rel), encoding='utf-8', errors='ignore').read()
    meta = {}; body = t
    m = re.match(r'---\n(.*?)\n---\n', t, re.S)
    if m:
        body = t[m.end():]
        for l in m.group(1).splitlines():
            mm = re.match(r'([A-Za-z_áéíóúñ]+):\s*"?(.*?)"?\s*$', l)
            if mm: meta[mm.group(1)] = mm.group(2)
    limpio = re.sub(r'\n{3,}', '\n\n', body).strip()
    fuente = rel.split('/')[0]; serie = '/'.join(rel.split('/')[1:-1])
    titulo = (meta.get('nombre') or meta.get('titulo') or f[:-3])[:500]
    head = ' | '.join(x for x in [titulo, meta.get('numero', ''), meta.get('materia', ''), meta.get('temas', ''), serie] if x)
    docs.write(json.dumps({'ruta': rel, 'fuente': fuente, 'serie': serie, 'titulo': titulo, 'numero': meta.get('numero', ''), 'fecha': meta.get('fecha', ''),
        'materia': (meta.get('materia') or meta.get('temas') or '')[:1000], 'municipalidad': meta.get('municipalidad') or meta.get('institucion') or meta.get('canton') or '',
        'estado': meta.get('estado') or (meta.get('marca_oficial', '').lower() if re.match(r'(Reconsiderado|Aclarado|Adicionado|Ampliado)\b', meta.get('marca_oficial', '')) else ''), 'enlace': meta.get('enlace', ''), 'largo': len(limpio), 'texto': limpio[:400000]}, ensure_ascii=False) + '\n'); nd += 1
    embs.write(json.dumps({'ruta': rel, 'titulo': titulo, 'texto': head + '\n' + limpio[:1600]}, ensure_ascii=False) + '\n')
    # Fragmentos (mismo corte que frag.py), con posiciones sobre el texto sin encabezado.
    pos = [(mm.start(), mm.end()) for mm in re.finditer(r'\S[\s\S]*?(?=\n\s*\n|\Z)', body)]
    frs = []; ini = fin = None
    def emitir(a, b):
        txt = re.sub(r'\s+', ' ', body[a:b]).strip()
        if len(txt) >= 120: frs.append((a, b, txt[:2000]))
    for a, b in pos:
        while b - a > 2400:
            if ini is not None: emitir(ini, fin); ini = None
            emitir(a, a + 2000); a = a + 1800
        if ini is None: ini, fin = a, b
        elif b - ini <= 2000: fin = b
        else: emitir(ini, fin); ini, fin = a, b
    if ini is not None: emitir(ini, fin)
    for o, (a, b, txt) in enumerate(frs):
        embs.write(json.dumps({'ruta': rel, 'orden': o, 'ini': a, 'fin': b, 'titulo': titulo[:120], 'texto': txt}, ensure_ascii=False) + '\n'); nf += 1
print(f'{nd} documentos nuevos, {nf} fragmentos')
