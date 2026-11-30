import sys,copy,re
from docx import Document
from docx.shared import Cm, Emu
from PIL import Image
f=sys.argv[1]; d=Document(f); R='/home/claude/recursos/png/'
sec=d.sections[0]; ALTO_MAX=sec.page_height-sec.top_margin-sec.bottom_margin-Cm(1.5)
WP='{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
def reemplaza(p,png,alt=None):
    inl=p._p.find('.//'+WP+'inline') or p._p.find('.//'+WP+'anchor')
    ext=inl.find(WP+'extent'); cx=int(ext.get('cx')); cy_old=int(ext.get('cy'))
    rid=p._p.xpath('.//a:blip/@r:embed')[0]; part=d.part.related_parts[rid]
    part._blob=open(png,'rb').read()
    w,h=Image.open(png).size; cy=int(cx*h/w)
    lim=max(cy_old,0) if png.endswith('intro_mapa.png') else ALTO_MAX
    if cy>lim: cx=int(cx*lim/cy); cy=int(lim)
    ext.set('cx',str(cx)); ext.set('cy',str(cy))
    for e in p._p.iter(A+'ext'):
        if e.get('cx'): e.set('cx',str(cx)); e.set('cy',str(cy))
    if alt:
        for dp in p._p.iter(WP+'docPr'): dp.set('descr',alt); dp.set('title',alt)
    return cx,cy
def por_alt(pref):
    out=[]
    for p in d.paragraphs:
        for dp in p._p.iter(WP+'docPr'):
            if (dp.get('descr') or '').startswith(pref): out.append(p)
    return out
log=[]
p=por_alt('Introducción: mapa del viaje'); assert len(p)==1
log.append(('intro_mapa',reemplaza(p[0],R+'intro_mapa.png','Introducción: mapa del viaje, ocho estaciones de la red a la persona')))
p=por_alt('Introducción: cinco rutas'); assert len(p)==1; log.append(('intro_rutas',reemplaza(p[0],R+'intro_rutas.png')))
for c,pref in [('cap01','Mapa del capítulo: 1.'),('cap02','Mapa del capítulo: 2.'),('cap03','Mapa del capítulo: 3.'),('cap04','Mapa del capítulo: 4.'),('conclusion','Mapa del capítulo: Conclusión')]:
    p=por_alt(pref); assert len(p)==1,pref; log.append((c,reemplaza(p[0],R+f'{c}_mapa.png')))
for t in sys.argv[2].split(','):
    n=int(t[1:]); p=[q for q in por_alt(f'Tema {n}.') if any((dp.get('descr') or '').endswith('mapa del tema') for dp in q._p.iter(WP+'docPr'))]
    assert len(p)==1,t; log.append((t,reemplaza(p[0],R+f'{t}_mapa.png')))
# mapas nuevos de los capítulos 5 y 6, copiando el párrafo del mapa del capítulo 4
modelo=por_alt('Mapa del capítulo: 4.')[0]
for h,c,alt in [('5. Con qué se cumple: los medios','cap05','Mapa del capítulo: 5. Con qué se cumple: los medios'),('6. Contrastar la medición','cap06','Mapa del capítulo: 6. Contrastar la medición')]:
    H=[q for q in d.paragraphs if q.style.name=='Heading 1' and q.text.strip()==h]; assert len(H)==1
    nxt=H[0]._p.getnext()
    if nxt is not None and nxt.xpath('.//a:blip'): print('ya tiene imagen',c); continue
    d.add_picture(R+f'{c}_mapa.png',width=Emu(int(modelo._p.find('.//'+WP+'extent').get('cx'))))
    np_=d.paragraphs[-1]._p; np_.getparent().remove(np_)
    old=np_.pPr
    if old is not None: np_.remove(old)
    np_.insert(0,copy.deepcopy(modelo._p.pPr))
    for dp in np_.iter(WP+'docPr'): dp.set('descr',alt); dp.set('title',alt)
    H[0]._p.addnext(np_); log.append((c,'insertado'))
d.save(f)
for l in log: print(l)
