# Tabla de subtemas de las líneas jurisprudenciales de la skill Muniverso: título, frases y documentos del acervo de cada subtema.
import re, json, glob, os, sys
D = sys.argv[1]
docs = [json.loads(l) for l in open('docs.jsonl') if l.strip()]
def fam(f):
    return {'pgr': r'PGR', 'tca': r'TCA|Contencioso|NexusPJ', 'sal': r'constitucional|Sala Primera|casación', 'tse': r'TSE|electoral'}.get(f[:3], '.')
num_re = re.compile(r'C-\d{3}-\d{4}|\d{1,6}-(?:19|20)\d{2}')
idx = {}
for d in docs:
    for n in set(num_re.findall(d['titulo'])): idx.setdefault(n, []).append(d)
out = []
for path in sorted(glob.glob(os.path.join(D, '*.md'))):
    f = os.path.basename(path); t = open(path).read().split('\n')
    tema = next((l.lstrip('# ').strip() for l in t if l.startswith('# ')), f)
    titulos = {}
    for l in t:
        m = re.match(r'^\| (\d+)\.? (?:\| )?([^|]{6,}?) \| (\d+) \|', l)
        if m and m.group(1) not in titulos: titulos[m.group(1)] = m.group(2).strip()
    grupos = {}; hdr = None
    for l in t:
        if l.startswith('| Número'): hdr = [c.strip() for c in l.strip().strip('|').split('|')]; continue
        if hdr and l.startswith('| ') and not re.match(r'^\|\s*-', l):
            c = [x.strip() for x in l.strip().strip('|').split('|')]
            if len(c) != len(hdr): hdr = None if not l.startswith('| ') else hdr; continue
            si = next((i for i, h in enumerate(hdr) if h.startswith('Subtema')), None)
            if si is None: continue
            sm = re.match(r'(\d+)', c[si]); nm = num_re.search(c[0])
            if not sm or not nm: continue
            g = grupos.setdefault(sm.group(1), {'nums': [], 'frases': []})
            g['nums'].append(nm.group(0)); g['frases'].append(c[-1])
        elif hdr and not l.startswith('|'): hdr = None
    for k, g in grupos.items():
        rutas = []
        for n in g['nums']:
            cand = [d for d in idx.get(n, []) if re.search(fam(f), d['fuente'], re.I)]
            if cand: rutas.append(cand[0]['ruta'])
        rutas = list(dict.fromkeys(rutas))
        if not rutas: continue
        tit = titulos.get(k, '')
        texto = f"{tema}. {tit}. " + " ".join(dict.fromkeys(g['frases']))[:1500]
        out.append({'archivo': f, 'n': int(k), 'titulo': tit or f'{tema} · subtema {k}', 'texto': texto, 'rutas': rutas})
json.dump(out, open('subtemas.json', 'w'), ensure_ascii=False)
print(len(out), 'subtemas;', sum(len(x['rutas']) for x in out), 'documentos enlazados')
for x in out[:3]: print(x['archivo'], x['n'], x['titulo'][:60], len(x['rutas']))
