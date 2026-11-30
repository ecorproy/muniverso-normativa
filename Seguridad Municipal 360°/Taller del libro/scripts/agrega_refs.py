"""Inserta en la lista de Referencias de una unidad las entradas del informe del constructor que falten, en su lugar alfabético.
Uso: agrega_refs.py entrada.docx salida.docx "Título de la unidad" ruta/zz_referencias.md"""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
fi, fo, titulo, rpath = sys.argv[1:5]; d = Document(fi)
N = lambda s: re.sub(r'\s+', ' ', s.replace('*', '').replace('[', '').replace(']', '').strip())
refs = [l for l in open(rpath).read().split('\n') if l.strip() and not l.startswith('#')]
P = d.paragraphs
a = [n for n, q in enumerate(P) if q.style.name.startswith('Heading') and q.text.strip() == titulo][0]; nivel = P[a].style.name
b = next((n for n in range(a + 1, len(P)) if P[n].style.name.startswith('Heading') and P[n].style.name <= nivel and P[n].text.strip() != 'Referencias' and re.match(r'^(\d+\. |Anexo|Conclusi|Introducci)', P[n].text.strip())), len(P))
hr = [n for n in range(a, b) if P[n].text.strip() == 'Referencias'][-1]
lista = [q for q in P[hr + 1:b] if q.text.strip()]; tiene = {N(q.text) for q in lista}
for k, ref in enumerate(refs):
    if N(ref) in tiene: continue
    np_ = copy.deepcopy(lista[0]._p)
    for ch in list(np_):
        if ch.tag != qn('w:pPr'): np_.remove(ch)
    for k2, seg in enumerate(ref.split('*')):
        if not seg: continue
        rr = np_.makeelement(qn('w:r'), {})
        if k2 % 2:
            rp = rr.makeelement(qn('w:rPr'), {}); rp.append(rp.makeelement(qn('w:i'), {})); rr.append(rp)
        t = rr.makeelement(qn('w:t'), {}); t.text = seg; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); rr.append(t); np_.append(rr)
    sig = next((N(r) for r in refs[k + 1:] if N(r) in tiene), None)
    dest = [q for q in lista if N(q.text) == sig] if sig else []
    (dest[0]._p.addprevious(np_) if dest else lista[-1]._p.addnext(np_)); print('ref nueva:', N(ref)[:100])
d.save(fo)
