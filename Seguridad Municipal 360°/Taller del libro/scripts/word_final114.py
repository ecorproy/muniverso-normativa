"""final113 -> final114: C-248-2025 en el tema 33 (donación para calle pública y cesión urbanística) y su referencia."""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi)
md = open('/home/claude/libro/t33/chk_X/t33.md').read()
def frase(desde):
    i = md.index(desde); j = md.index('\n', i); f = md[i:j]; assert '*' not in f and '[[' not in f; return f
def agrega(fin_par, desde):
    ps = [p for p in d.paragraphs if p.text.rstrip().endswith(fin_par)]; assert len(ps) == 1, (fin_par, len(ps))
    p = ps[0]; r = copy.deepcopy(p.runs[-1]._r)
    for x in r.findall(qn('w:rPr')): r.remove(x)
    ts = r.findall(qn('w:t'))
    for x in ts[1:]: r.remove(x)
    ts[0].text = frase(desde); ts[0].set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); p._p.append(r)
agrega('tiene que comprarla, recibirla o expropiarla.', ' La voluntad del propietario tampoco basta.')
agrega('porque esos planos fijarán para siempre qué es de todos.', ' El orden importa también al revés.')
refs = [l for l in open('/home/claude/libro/t33/chk_X/zz_referencias.md').read().split('\n') if l.strip()]
k = [n for n, l in enumerate(refs) if 'Dictamen C-248-2025' in l][0]; nueva = refs[k]; sig = refs[k + 1].replace('*', '')
P = d.paragraphs
a = [n for n, q in enumerate(P) if q.style.name == 'Heading 2' and q.text.strip() == '33. Espacio público y movilidad'][0]
b = next(n for n in range(a + 1, len(P)) if P[n].style.name == 'Heading 1' or (P[n].style.name == 'Heading 2' and re.match(r'^\d+\. ', P[n].text.strip())))
hr = [n for n in range(a, b) if P[n].text.strip() == 'Referencias'][-1]
lista = [q for q in P[hr + 1:b] if q.text.strip()]
np_ = copy.deepcopy(lista[0]._p)
for ch in list(np_):
    if ch.tag != qn('w:pPr'): np_.remove(ch)
for k2, seg in enumerate(nueva.split('*')):
    if not seg: continue
    rr = np_.makeelement(qn('w:r'), {})
    if k2 % 2:
        rp = rr.makeelement(qn('w:rPr'), {}); rp.append(rp.makeelement(qn('w:i'), {})); rr.append(rp)
    t = rr.makeelement(qn('w:t'), {}); t.text = seg; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); rr.append(t); np_.append(rr)
dest = [q for q in lista if q.text.startswith(sig[:60])]; assert dest
dest[0]._p.addprevious(np_)
d.save(fo); print('listo')
