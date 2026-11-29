"""Sustituye las páginas de las figuras 9 y 13 por sus versiones con letra mayor (mismo contenido), conservando el ancho."""
import sys, hashlib
from docx import Document
from docx.oxml.ns import qn
from PIL import Image
fi, fo, viejo_dir = sys.argv[1:4]; d = Document(fi)
N = '/home/claude/figuras/nuevas/'
mapa = {hashlib.md5(open(f'{viejo_dir}/{n}.png', 'rb').read()).hexdigest(): N + n + '.png'
        for n in ['c4_proceso_a1', 'c4_proceso_a2', 'c4_proceso_b1', 'c4_proceso_b2', 'c4_contraste_a1', 'c4_contraste_a2', 'c4_contraste_b1', 'c4_contraste_b2']}
n = 0
for pic in d.element.body.iter(qn('pic:pic')):
    part = d.part.related_parts[pic.find('.//' + qn('a:blip')).get(qn('r:embed'))]
    png = mapa.get(hashlib.md5(part.blob).hexdigest())
    if not png: continue
    part._blob = open(png, 'rb').read(); w, h = Image.open(png).size
    inl = pic.getparent().getparent().getparent(); ext = inl.find(qn('wp:extent')); cx = int(ext.get('cx')); cy = round(cx * h / w)
    for e in (ext, pic.find('.//' + qn('a:ext'))): e.set('cx', str(cx)); e.set('cy', str(cy))
    n += 1
assert n == 8, n
d.save(fo); print('imágenes', n)
