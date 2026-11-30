import sys,copy
from docx import Document
from docx.shared import Emu
from PIL import Image
f=sys.argv[1]; d=Document(f); R='/home/claude/recursos/png/'
WP='{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'; A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
def por_alt(pref):
    return [p for p in d.paragraphs if any((dp.get('descr') or '').startswith(pref) for dp in p._p.iter(WP+'docPr'))]
def par(start):
    h=[p for p in d.paragraphs if p.text.startswith(start)]; assert len(h)==1,(start,len(h)); return h[0]
def ajusta(p,png,alt):
    ext=p._p.find('.//'+WP+'extent'); cx=int(ext.get('cx'))
    rid=p._p.xpath('.//a:blip/@r:embed')[0]; d.part.related_parts[rid]._blob=open(png,'rb').read()
    w,h=Image.open(png).size; cy=int(cx*h/w); ext.set('cy',str(cy))
    for e in p._p.iter(A+'ext'):
        if e.get('cx'): e.set('cx',str(cx)); e.set('cy',str(cy))
    for dp in p._p.iter(WP+'docPr'): dp.set('descr',alt); dp.set('title',alt)
modelo=por_alt('Para entender la captura: lo que se ve')[0]
cx=int(modelo._p.find('.//'+WP+'extent').get('cx'))
def nueva(after,png,alt):
    d.add_picture(png,width=Emu(cx)); np_=d.paragraphs[-1]._p; np_.getparent().remove(np_)
    if np_.pPr is not None: np_.remove(np_.pPr)
    np_.insert(0,copy.deepcopy(modelo._p.pPr))
    for dp in np_.iter(WP+'docPr'): dp.set('descr',alt); dp.set('title',alt)
    after._p.addnext(np_); return np_
# telaraña: actualizar y mover al final de «Los doce hilos»
t=por_alt('Para entender la captura: la telaraña de Vermissa'); assert len(t)==1; t=t[0]
ajusta(t,R+'cap01_vermissa_telarana.png','Para entender la captura: la telaraña de Vermissa, doce hilos')
par('No hace falta que estén los doce hilos')._p.addnext(t._p)
# revise: actualizar y mover antes de la frase final
r=por_alt('Revise en su municipalidad: los hilos que no deben'); assert len(r)==1; r=r[0]
ajusta(r,R+'cap01_vermissa_revise.png','Revise en su municipalidad: los hilos que no deben tener dueño, nueve preguntas')
cel=par('Su contrario es la célula del capítulo 3')
e1=nueva(cel,R+'cap01_vermissa_celula.png','Para entender la captura: Vermissa y la célula')
e1.addnext(r._p)
nueva(par('Son dos problemas distintos.'),R+'cap01_vermissa_dos.png','Para entender la captura: dos telarañas, Moriarty y McGinty')
nueva(par('Esa distancia tiene cuatro escalones'),R+'cap01_vermissa_escalones.png','Para entender la captura: del rumor a la responsabilidad')
e2=nueva(par('La hipótesis tiene bordes.'),R+'cap01_vermissa_minimo.png','Una hipótesis para examinar: la municipalidad del mínimo suficiente')
from docx.text.paragraph import Paragraph
nueva(Paragraph(e2,cel._parent),R+'cap01_vermissa_ejercicio.png','Ejercicio: ¿falla de gestión o captura?')
# «municipio» en la introducción
n=0
for p in d.paragraphs:
    for ru in p.runs:
        if 'que muestra lo contrario, un municipio cuyas instituciones' in ru.text:
            ru.text=ru.text.replace('un municipio cuyas instituciones','un gobierno local cuyas instituciones'); n+=1
print('municipio corregido',n)
d.save(f)
