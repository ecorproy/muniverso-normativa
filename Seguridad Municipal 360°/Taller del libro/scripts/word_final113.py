"""final112 (con huecos del capítulo 4 rellenados) -> final113: TCA 5767-2026 en el capítulo 2 y su referencia."""
import sys, copy
from docx import Document
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi)
md = open('/home/claude/libro/cap02/chk_X/all.md').read()
i = md.index(' El mismo tribunal ha marcado también'); j = md.index('\n', i); frase = md[i:j]
assert '*' not in frase and '[[' not in frase
ps = [p for p in d.paragraphs if p.text.rstrip().endswith('La advertencia de Leiva tiene ahí un ejemplo reciente.')]; assert len(ps) == 1
p = ps[0]; r = copy.deepcopy(p.runs[-1]._r)
for x in r.findall(qn('w:rPr')): r.remove(x)
ts = r.findall(qn('w:t'))
for x in ts[1:]: r.remove(x)
ts[0].text = frase; ts[0].set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); p._p.append(r)
refs = [l for l in open('/home/claude/libro/cap02/chk_X/zz_referencias.md').read().split('\n') if l.strip()]
k = [n for n, l in enumerate(refs) if 'Resolución N.° 5767-2026' in l][0]; nueva = refs[k]; sig = refs[k + 1].replace('*', '') if k + 1 < len(refs) else None
P = d.paragraphs
h2 = [n for n, q in enumerate(P) if q.style.name == 'Heading 1' and q.text.strip() == '2. Lo local en el artículo 169'][0]
fin = next(n for n in range(h2 + 1, len(P)) if P[n].style.name == 'Heading 1')
hr = [n for n in range(h2, fin) if P[n].text.strip() == 'Referencias'][-1]
lista = [q for q in P[hr + 1:fin] if q.text.strip()]
modelo = lista[0]
np_ = copy.deepcopy(modelo._p)
for ch in list(np_):
    if ch.tag != qn('w:pPr'): np_.remove(ch)
for k2, seg in enumerate(nueva.split('*')):
    if not seg: continue
    rr = np_.makeelement(qn('w:r'), {})
    if k2 % 2:
        rp = rr.makeelement(qn('w:rPr'), {}); rp.append(rp.makeelement(qn('w:i'), {})); rr.append(rp)
    t = rr.makeelement(qn('w:t'), {}); t.text = seg; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); rr.append(t); np_.append(rr)
dest = [q for q in lista if sig and q.text.startswith(sig[:60])]
(dest[0]._p.addprevious(np_) if dest else lista[-1]._p.addnext(np_))
d.save(fo); print('listo', bool(dest))
