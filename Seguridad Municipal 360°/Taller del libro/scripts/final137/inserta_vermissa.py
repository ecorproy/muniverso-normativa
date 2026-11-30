import copy,sys
from docx import Document
from docx.shared import Cm
fi,fo=sys.argv[1:3]; d=Document(fi); R='/home/claude/recursos/png/'
P=d.paragraphs
h=[i for i,p in enumerate(P) if p.style.name=='Heading 1' and p.text.strip()=='1. La red'][0]
modelo=next(P[i] for i in range(h+1,h+5) if P[i]._p.xpath('.//w:drawing'))
def imagen(after_p,png,alt,ancho=16):
    d.add_picture(png,width=Cm(ancho)); np_=d.paragraphs[-1]._p; np_.getparent().remove(np_)
    ppr=modelo._p.pPr
    if ppr is not None:
        old=np_.pPr
        if old is not None: np_.remove(old)
        np_.insert(0,copy.deepcopy(ppr))
    for dp in np_.xpath('.//wp:docPr'): dp.set('descr',alt); dp.set('title',alt)
    after_p._p.addnext(np_)
for start,png,alt in [('Arthur Conan Doyle escribió en 1915','cap01_vermissa_telarana.png','Para entender la captura: la telaraña de Vermissa'),
                      ('En ese párrafo de novela están','cap01_vermissa_forma.png','Para entender la captura: lo que se ve y lo que ocurre'),
                      ('Holmes conoce otra red parecida','cap01_vermissa_revise.png','Revise en su municipalidad: los hilos que no deben tener dueño')]:
    ps=d.paragraphs; k=[i for i,p in enumerate(ps) if p.text.startswith(start)]; assert len(k)==1,start
    imagen(ps[k[0]],R+png,alt)
d.save(fo); print('ok')
