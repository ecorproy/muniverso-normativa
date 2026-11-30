"""Inserta en el Word un párrafo nuevo (texto del constructor, sin formato interno) después del párrafo que empieza con el ancla.
Uso: agrega_parrafo.py entrada.docx salida.docx ruta.md "inicio del párrafo ancla" "inicio del párrafo nuevo" """
import sys, copy
from docx import Document
from docx.text.paragraph import Paragraph
fi, fo, mdp, ancla, ini = sys.argv[1:6]; d = Document(fi)
md = open(mdp).read().split('\n'); nuevo = [l for l in md if l.startswith(ini)]; assert len(nuevo) == 1; nuevo = nuevo[0]; assert '*' not in nuevo
ps = [p for p in d.paragraphs if p.text.startswith(ancla)]; assert len(ps) == 1, len(ps); p = ps[0]
np_ = copy.deepcopy(p._p); p._p.addnext(np_); q = Paragraph(np_, p._parent)
for r in q.runs[1:]: r._r.getparent().remove(r._r)
q.runs[0].text = nuevo
for r in q.runs: r.italic = None; r.bold = None
d.save(fo); print('párrafo insertado')
