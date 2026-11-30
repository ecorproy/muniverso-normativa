"""Inserta en el Word un párrafo nuevo (texto del constructor, sin formato interno) después del párrafo que empieza con el ancla.
Uso: agrega_parrafo.py entrada.docx salida.docx ruta.md "inicio del párrafo ancla" "inicio del párrafo nuevo" """
import sys, copy
from docx import Document
from docx.text.paragraph import Paragraph
fi, fo, mdp, ancla, ini = sys.argv[1:6]; d = Document(fi)
md = open(mdp).read().split('\n'); nuevo = [l for l in md if l.startswith(ini)]; assert len(nuevo) == 1; nuevo = nuevo[0]
ps = [p for p in d.paragraphs if p.text.startswith(ancla)]; assert len(ps) == 1, len(ps); p = ps[0]
np_ = copy.deepcopy(p._p); p._p.addnext(np_); q = Paragraph(np_, p._parent)
import re as _re
for r in q.runs[1:]: r._r.getparent().remove(r._r)
trozos = _re.split(r'\*([^*]+)\*', nuevo)
q.runs[0].text = trozos[0]; q.runs[0].italic = None; q.runs[0].bold = None
ult = q.runs[0]._r
for k, tz in enumerate(trozos[1:], 1):
    if not tz: continue
    nr = copy.deepcopy(ult); ult.addnext(nr); ult = nr
    from docx.text.run import Run
    R = Run(nr, q); R.text = tz; R.bold = None; R.italic = True if k % 2 == 1 else None
d.save(fo); print('párrafo insertado')
