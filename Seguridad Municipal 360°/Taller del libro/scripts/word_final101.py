"""Word final100 -> final101: síntesis visuales («Lo esencial del cuadrante») de los cuadrantes I y II, después de su portada, para igualar los cuatro cuadrantes."""
import sys, copy
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi)
F = '/home/claude/medicion/fig/'
def pic_run(png):
    tmp = d.add_paragraph(); run = tmp.add_run(); run.add_picture(png, width=Cm(16))
    r = run._r; tmp._p.getparent().remove(tmp._p); return r
for tit, png in (('Cuadrante I. Vida', 'sint_cuadrante1.png'), ('Cuadrante II. Dignidad', 'sint_cuadrante2.png')):
    h = [p for p in d.paragraphs if p.text == tit and p.style.name.startswith('Heading')]; assert len(h) == 1, tit
    q = h[0]._p.getnext()
    while not list(q.iter(qn('pic:pic'))): q = q.getnext()
    nuevo = copy.deepcopy(q)
    for r in nuevo.findall(qn('w:r')): nuevo.remove(r)
    r = pic_run(F + png); nuevo.append(r)
    r.find('.//' + qn('wp:docPr')).set('descr', 'Lo esencial del ' + tit.split('.')[0].lower())
    q.addnext(nuevo)
d.save(fo); print('listo')
