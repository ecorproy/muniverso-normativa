"""Word final102 -> final103: legibilidad impresa. Figura 6 recortada y con letra mayor a 16 cm; figuras 9 y 13 rediseñadas
en cuatro páginas cada una con letra mínima de 18 px (6,8 pt); figuras de caso de los temas 8 y 31 a 16 cm de ancho."""
import sys, copy, hashlib
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn
from PIL import Image
fi, fo = sys.argv[1:3]; d = Document(fi)
N = '/home/claude/figuras/nuevas/'
def md5(f): return hashlib.md5(open(f, 'rb').read()).hexdigest()
def pics():
    out = []
    for pic in d.element.body.iter(qn('pic:pic')):
        part = d.part.related_parts[pic.find('.//' + qn('a:blip')).get(qn('r:embed'))]
        out.append((pic, part, hashlib.md5(part.blob).hexdigest()))
    return out
def busca(h):
    r = [x for x in pics() if x[2] == h]; assert len(r) == 1, (h, len(r)); return r[0]
def pon(pic, part, png, ancho_cm=None):
    part._blob = open(png, 'rb').read(); w, h = Image.open(png).size
    inl = pic.getparent().getparent().getparent(); ext = inl.find(qn('wp:extent'))
    cx = int(ancho_cm * 360000) if ancho_cm else int(ext.get('cx')); cy = round(cx * h / w)
    for e in (ext, pic.find('.//' + qn('a:ext'))): e.set('cx', str(cx)); e.set('cy', str(cy))
def parrafo_imagen(png, modelo_p):
    tmp = d.add_paragraph(); run = tmp.add_run(); run.add_picture(png, width=Cm(16))
    p = tmp._p; p.getparent().remove(p)
    ppr = modelo_p.find(qn('w:pPr'))
    if ppr is not None:
        old = p.find(qn('w:pPr'))
        if old is not None: p.remove(old)
        p.insert(0, copy.deepcopy(ppr))
    return p
def parrafo_de(pic): return [e for e in pic.iterancestors() if e.tag == qn('w:p')][0]
def tope(pic): return [e for e in pic.iterancestors() if e.getparent() is d.element.body][0]
OLD = {k: md5(v) for k, v in {'cel': '/tmp/celula_old.png', 'pa': '/tmp/old_proceso_a.png', 'pb': '/tmp/old_proceso_b.png',
       'ca': '/tmp/old_contraste_a.png', 'cb': '/tmp/old_contraste.png', 't08': '/home/claude/recursos/png/t08_caso.png', 't31': '/home/claude/recursos/png/t31_caso.png'}.items()}
# figura 6
pic, part, _ = busca(OLD['cel']); pon(pic, part, '/home/claude/figuras/celula.png', 16)
# paneles A: imagen 1 en su lugar, imagen 2 en un párrafo nuevo a continuación
for k, a1, a2 in (('pa', 'c4_proceso_a1.png', 'c4_proceso_a2.png'), ('ca', 'c4_contraste_a1.png', 'c4_contraste_a2.png')):
    pic, part, _ = busca(OLD[k]); pon(pic, part, N + a1, 16)
    p = parrafo_de(pic); assert tope(pic) is p
    p.addnext(parrafo_imagen(N + a2, p))
# paneles B (dentro de la tabla con la leyenda): imagen 1 en un párrafo antes de la tabla, imagen 2 en la tabla
for k, b1, b2 in (('pb', 'c4_proceso_b1.png', 'c4_proceso_b2.png'), ('cb', 'c4_contraste_b1.png', 'c4_contraste_b2.png')):
    pic, part, _ = busca(OLD[k]); pon(pic, part, N + b2, 16)
    t = tope(pic); assert t.tag == qn('w:tbl')
    modelo = t.getprevious()
    while modelo is not None and modelo.tag != qn('w:p'): modelo = modelo.getprevious()
    nuevo = parrafo_imagen(N + b1, d.element.body.makeelement(qn('w:p'), {}))
    nuevo.insert(0, d.element.body.makeelement(qn('w:pPr'), {}))
    jc = nuevo.find(qn('w:pPr')).makeelement(qn('w:jc'), {qn('w:val'): 'center'}); nuevo.find(qn('w:pPr')).append(jc)
    t.addprevious(nuevo)
# figuras de caso a 16 cm
for k in ('t08', 't31'):
    pic, part, _ = busca(OLD[k]); pon(pic, part, '/home/claude/recursos/png/' + k + '_caso.png', 16)
d.save(fo); print('listo')
