"""final120 -> final121: origen colonial de la milla y párrafo sobre la Real Cédula (tema 30)."""
import sys, copy
from docx import Document
from docx.oxml.ns import qn
XS = '{http://www.w3.org/XML/1998/namespace}space'
fi, fo = sys.argv[1:3]; d = Document(fi)
md = open('/home/claude/libro/t30/chk_X/t30.md').read().split('\n')
hist = [l for l in md if l.startswith('La franja costera es pública desde antes de la República.')][0]
rc = [l for l in md if l.startswith('Esa historia responde también a quien invoca')][0]
assert '*' not in hist + rc
ps = [p for p in d.paragraphs if p.text.startswith('La franja costera es pública desde hace casi dos siglos.')]; assert len(ps) == 1; p = ps[0]
for r in p.runs[1:]: r._r.getparent().remove(r._r)
p.runs[0].text = hist
np_ = copy.deepcopy(p._p); p._p.addnext(np_)
from docx.text.paragraph import Paragraph
q = Paragraph(np_, p._parent); q.runs[0].text = rc
d.save(fo); print('listo')
