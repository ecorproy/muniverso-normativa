"""final119 -> final120: historia de la zona marítimo terrestre al inicio de «La costa» (tema 30), con C-097-1997 y C-240-2023."""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
XS = '{http://www.w3.org/XML/1998/namespace}space'
fi, fo = sys.argv[1:3]; d = Document(fi)
md = open('/home/claude/libro/t30/chk_X/t30.md').read().replace('*', '').split('\n')
par = [l for l in md if l.startswith('La franja costera es pública desde hace casi dos siglos')][0]
ps = [p for p in d.paragraphs if p.text.startswith('En la costa la ley es más directa que en ninguna otra parte.')]; assert len(ps) == 1
base = ps[0]; np_ = copy.deepcopy(base._p)
for ch in list(np_):
    if ch.tag != qn('w:pPr'): np_.remove(ch)
r = copy.deepcopy(base.runs[0]._r)
for x in r.findall(qn('w:rPr')): r.remove(x)
for x in r.findall(qn('w:t'))[1:]: r.remove(x)
t = r.find(qn('w:t')); t.text = par; t.set(XS, 'preserve'); np_.append(r); base._p.addprevious(np_)
# las menciones siguientes de esos dictámenes en el tema pasan a la forma corta
largo = {'Procuraduría General de la República, dictamen C-097-1997, 1997, ': 'C-097-1997, ', 'Procuraduría General de la República, dictamen C-240-2023, 2023, ': 'C-240-2023, '}
P = d.paragraphs; a = [i for i, q in enumerate(P) if q.text.strip() == '30. Ambiente y arbolado'][0]
b = next(i for i in range(a + 1, len(P)) if P[i].style.name == 'Heading 2' and re.match(r'^\d+\. ', P[i].text.strip()))
for q in P[a:b]:
    if q.text.startswith('La franja costera es pública'): continue
    for rr in q.runs:
        for L, C in largo.items():
            if L in rr.text: rr.text = rr.text.replace(L, C)
d.save(fo); print('listo')
d = Document(fo)
for q in d.paragraphs:
    for rr in q.runs:
        if '(C-240-2023, conclusión 1)' in rr.text: rr.text = rr.text.replace('(C-240-2023, conclusión 1)', '(C-240-2023, concl. 1)')
        if '(C-097-1997, conclusión' in rr.text: print('revisar C-097', rr.text[:80])
d.save(fo); print('abreviaturas')
