"""Word final84 -> final85: figura 9 actualizada (c4_proceso.png v2), misma anchura."""
import sys
from docx import Document
from docx.oxml.ns import qn
from PIL import Image
fi,fo=sys.argv[1],sys.argv[2]
PNG='/home/claude/figuras/nuevas/c4_proceso.png'
d=Document(fi); n=0
for pic in d.element.body.iter(qn('pic:pic')):
    c=pic.find(qn('pic:nvPicPr')).find(qn('pic:cNvPr'))
    if c.get('descr','').endswith('/c4_proceso.png'):
        blip=pic.find('.//'+qn('a:blip')); rid=blip.get(qn('r:embed'))
        part=d.part.related_parts[rid]; part._blob=open(PNG,'rb').read()
        w,h=Image.open(PNG).size
        inl=pic.getparent().getparent().getparent()   # wp:inline
        ext=inl.find(qn('wp:extent')); cy=int(ext.get('cy')); cx=round(cy*w/h)   # misma altura que la v1: no mueve la paginación
        ext.set('cx',str(cx)); pic.find('.//'+qn('a:ext')).set('cx',str(cx)); n+=1
assert n==1,n
# Evitar el hueco en la página anterior: la figura pasa después del párrafo «De ese mismo deber…»,
# que la precede en el razonamiento y deja que el texto llene la página.
tbl=[e for e in d.element.body if e.tag==qn('w:tbl') and any(c.get('descr','').endswith('/c4_proceso.png') for c in e.iter(qn('pic:cNvPr')))]
assert len(tbl)==1; tbl=tbl[0]
sig=tbl.getnext()
txt=''.join(sig.itertext())
assert txt.startswith('De ese mismo deber sale el índice'),txt[:60]
sig.addnext(tbl)
# Figura 10 (página completa): se corre 3 párrafos para que el texto llene la página anterior y no quede hueco.
t10=[e for e in d.element.body if e.tag==qn('w:tbl') and any(c.get('descr','').endswith('/c4_flujo.png') for c in e.iter(qn('pic:cNvPr')))]
assert len(t10)==1; t10=t10[0]
a=t10
for _ in range(3): a=a.getnext()
assert a.tag==qn('w:p')
a.addnext(t10)
d.save(fo); print('figura 9 reemplazada', cy)
