import sys
from docx import Document
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
f=sys.argv[1]; d=Document(f); body=d.element.body
toc=next(e for e in body if e.tag==qn('w:sdt'))
assert not any('Dedicatoria' in ''.join(t.text or '' for t in e.iter(qn('w:t'))) for e in list(body)[:6]), 'ya existe'
TIT='Dedicatoria y agradecimientos'
TXT=['A mi familia, razón y fundamento de tantos esfuerzos.',
'A mi amada esposa, María Jiménez Alfaro; a mi hijo, Ian, y a mis hijas, Grace María, Ely, Lyz y Eva Yolanda, quienes dan sentido a mi caminar y me recuerdan que, más allá de cualquier realización intelectual o profesional, los mayores tesoros de la vida tienen nombre, rostro y corazón.',
'A mi padre, a mi hermana y a mi hermano, con el profundo deseo de que la vida me conceda el privilegio de tenerlos a mi lado durante eones.',
'Sin lugar a dudas, al Grupo Editorial Tirant lo Blanch, por su invaluable contribución a la difusión del conocimiento jurídico y por el honor de permitirme formar parte de su familia editorial.',
'Al Lic. Rafael Ángel Rodríguez Salazar y a la Licda. Yamileth Fernández Sandí, por las oportunidades brindadas, por la confianza depositada en mi persona y por haber contribuido a mi crecimiento profesional.',
'Al magistrado Dr. Jorge Leiva Poveda, por esa admirable e incesante inquietud intelectual en la búsqueda del saber, que transmite generosamente a través de sus obras y que inspira a quienes entendemos el Derecho como un conocimiento en permanente construcción. Su pensamiento ha sido, además, un estímulo fundamental en el camino intelectual que dio origen a esta obra.',
'Y, como siempre, a mi querida madre, Yolanda García Villarreal, a quien extraño todos los días y llevo eternamente en mi corazón.',
'Mamá, aunque el tiempo avance y la vida me permita alcanzar nuevas metas, ninguna de ellas deja de llevar algo de vos. Tu ausencia física no ha disminuido tu presencia en mi vida. Seguís estando en mis pensamientos, en mis esfuerzos, en mis sueños y en cada una de las páginas que escribo.',
'A vos, como siempre y para siempre, también te pertenece esta obra.']
FIRMA=['Edward Cortés García','Poás, Alajuela, Costa Rica.','30 de noviembre de 2026, 9:21 a. m.']
nuevos=[]
def par(texto,estilo,**kw):
    p=d.add_paragraph(style=estilo); r=p.add_run(texto)
    if kw.get('it'): r.italic=True
    if kw.get('bold'): r.bold=True
    if kw.get('der'): p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    if kw.get('salto'): p.paragraph_format.page_break_before=True
    if kw.get('antes') is not None: p.paragraph_format.space_before=kw['antes']
    e=p._p; e.getparent().remove(e); nuevos.append(e)
par(TIT,'TOC Heading',salto=True)
for i,t in enumerate(TXT): par(t,'First Paragraph' if i==0 else 'Body Text',it=True)
par(FIRMA[0],'Body Text',der=True,bold=True,antes=Pt(18))
for t in FIRMA[1:]: par(t,'Body Text',der=True)
for e in nuevos: toc.addprevious(e)
d.save(f); print('dedicatoria',len(nuevos),'párrafos')
