"""Word final99 -> final100: precisiones de la fase 9 (séptima tesis, «una más», Contraloría) y figuras para personas adultas: 16 (lo que se mide y lo que corresponde), 18 (cómo leer una fila del anexo A), 19 (ruta del anexo B), síntesis de los cuadrantes III y IV; figura 17 y mapa del viaje actualizados."""
import re,sys,copy,unicodedata
from docx import Document
from docx.shared import Cm
from docx.text.paragraph import Paragraph
fi,fo=sys.argv[1:3]; d=Document(fi); L='/home/claude/libro/'; RP='/home/claude/recursos/png/'
def P(): return d.paragraphs
def bloques(f): return [b.strip() for b in open(f,encoding='utf-8').read().split('\n\n') if b.strip()]
def busca(f,ini):
    r=[b for b in bloques(f) if b.startswith(ini)]; assert len(r)==1,(f,ini,len(r)); return r[0]
def runs(p,t):
    for k,part in enumerate(re.split(r'\*([^*]+)\*',t)):
        if part: r=p.add_run(part); r.italic=True if k%2 else None
def rango(titulo,nivel):
    ps=P(); h=[i for i,p in enumerate(ps) if p.style.name==nivel and p.text.strip()==titulo]; assert len(h)==1,titulo
    def fin(p): return p.style.name=='Heading 1' or (nivel=='Heading 2' and p.style.name=='Heading 2' and p.paragraph_format.page_break_before)
    e=next((i for i in range(h[0]+1,len(ps)) if fin(ps[i])),len(ps)); return h[0],e
def par(ini,a,b):
    ps=P(); k=[i for i in range(a,b) if ps[i].text.startswith(ini)]; assert len(k)==1,(ini,len(k)); return ps[k[0]]
def nuevo_despues(p,texto,estilo='Body Text'):
    n=copy.deepcopy(p._p)
    for ch in list(n):
        if not ch.tag.endswith('}pPr'): n.remove(ch)
    p._p.addnext(n); q=Paragraph(n,p._parent); q.style=d.styles[estilo]
    pf=q.paragraph_format; pf.page_break_before=None
    runs(q,texto); return q
def reemplaza(p,texto):
    for r in list(p.runs): r._r.getparent().remove(r._r)
    runs(p,texto)
modelo=None  # las leyendas van ahora dentro de tablas flotantes
def imagen(after,png,alt,ancho=16):
    d.add_picture(png,width=Cm(ancho)); np_=P()[-1]._p; np_.getparent().remove(np_)
    if np_.pPr is not None: np_.remove(np_.pPr)
    if modelo._p.pPr is not None: np_.insert(0,copy.deepcopy(modelo._p.pPr))
    for dp in np_.xpath('.//wp:docPr'): dp.set('descr',alt); dp.set('title',alt)
    after._p.addnext(np_)
def clave(t): return unicodedata.normalize('NFD',t.lower()).encode('ascii','ignore').decode()
def ref(titulo,nivel,texto):
    a,b=rango(titulo,nivel); ps=P()
    h=[i for i in range(a,b) if ps[i].text=='Referencias' and ps[i].style.name.startswith('Heading')][0]
    refs=[]; i=h+1
    while i<b and not ps[i].style.name.startswith('Heading') and ps[i].text.strip(): refs.append(ps[i]); i+=1
    plano=re.sub(r'\*','',texto)
    if any(r.text==plano for r in refs): return
    pos=next((k for k,r in enumerate(refs) if clave(r.text)>clave(plano)),len(refs))
    if pos==0:
        nuevo_despues(ps[h],texto,'First Paragraph'); refs[0].style=d.styles['Body Text']
    else: nuevo_despues(refs[pos-1],texto,'Body Text')


import subprocess, difflib
REPO='/home/claude/repo/360/Seguridad Municipal 360°/Taller del libro/Capítulos/'
def plano(t): return re.sub(r'\*','',re.sub(r'^> ','',t))
def parrafos(t): return [b.strip() for b in t.split('\n\n') if b.strip() and not b.startswith('#') and not b.startswith('[[')]
def viejo(c): return subprocess.run(['git','-C','/home/claude/repo/360','show','HEAD:Seguridad Municipal 360°/Taller del libro/Capítulos/'+c+'/out/'+('all' if c=='cap02' else c)+'.md'],capture_output=True,text=True).stdout
def cuerpo_md(t): return t.split('\n## Referencias')[0]
def aplica(c,titulo,nivel):
    a_=parrafos(cuerpo_md(viejo(c))); b_=parrafos(cuerpo_md(open(L+c+'/chk_X/'+c+'.md',encoding='utf-8').read()))
    for tag,i1,i2,j1,j2 in reversed(difflib.SequenceMatcher(None,a_,b_,autojunk=False).get_opcodes()):
        if tag=='equal': continue
        a,b=rango(titulo,nivel); ps=P()
        def busca_w(md):
            k=[i for i in range(a,b) if ps[i].text.strip()==plano(md).strip()]
            assert len(k)==1,(c,md[:60],len(k)); return ps[k[0]]
        if tag=='replace' and i2-i1==j2-j1:
            for x,y in zip(a_[i1:i2],b_[j1:j2]): reemplaza(busca_w(x),y)
        elif tag=='insert':
            q=busca_w(a_[i1-1])
            for y in b_[j1:j2]: q=nuevo_despues(q,y)
        elif tag=='replace' and j2-j1>i2-i1:
            ws=[busca_w(x) for x in a_[i1:i2]]
            for w,y in zip(ws,b_[j1:j1+i2-i1]): reemplaza(w,y)
            q=ws[-1]
            for y in b_[j1+i2-i1:j2]: q=nuevo_despues(q,y)
        else: raise SystemExit((c,tag,i1,i2,j1,j2))
def quita_ref(titulo,nivel,ini):
    a,b=rango(titulo,nivel); ps=P()
    k=[i for i in range(a,b) if ps[i].text.startswith(ini)]; assert len(k)==1
    e=ps[k[0]]._p; e.getparent().remove(e)

from docx.shared import Pt
from docx.oxml.ns import qn
import unicodedata
def bloques_md(t):
    out=[]
    for b in t.split('\n\n'):
        b=b.strip()
        if not b or b.startswith('[[') or b.startswith('<?') or b.startswith('# '): continue
        out.append(b)
    return out
def nuevo_md(q,b):
    if b.startswith('## '): return nuevo_despues(q,b[3:],'Heading 2')
    if b.startswith('### '): return nuevo_despues(q,b[4:],'Heading 3')
    return nuevo_despues(q,b)
def aplica3(c,titulo,nivel):
    a_=bloques_md(cuerpo_md(viejo(c))); b_=bloques_md(cuerpo_md(open(L+c+'/chk_X/'+('all' if c=='cap02' else c)+'.md',encoding='utf-8').read()))
    n=0
    for tag,i1,i2,j1,j2 in reversed(difflib.SequenceMatcher(None,a_,b_,autojunk=False).get_opcodes()):
        if tag=='equal': continue
        a,b=rango(titulo,nivel); ps=P()
        def busca_w(md):
            t=plano(md[3:] if md.startswith('## ') else md).strip()
            k=[i for i in range(a,b) if ps[i].text.strip()==t]
            assert len(k)==1,(c,md[:60],len(k)); return ps[k[0]]
        if tag=='replace' and i2-i1==j2-j1:
            for x,y in zip(a_[i1:i2],b_[j1:j2]): reemplaza(busca_w(x),y); n+=1
        elif tag in ('insert','replace'):
            ws=[busca_w(x) for x in a_[i1:i2]]
            for w,y in zip(ws,b_[j1:j1+(i2-i1)]): reemplaza(w,y); n+=1
            q=ws[-1] if ws else busca_w(a_[i1-1])
            for y in b_[j1+(i2-i1):j2]: q=nuevo_md(q,y); n+=1
        else: raise SystemExit((c,tag))
    print(c,'cambios',n)
def refs_en_orden(c,titulo,nivel):
    zz=[x.strip() for x in open(L+c+'/chk_X/zz_referencias.md',encoding='utf-8').read().split('\n\n') if x.strip() and not x.startswith('#')]
    n=0
    for k,z in enumerate(zz):
        a,b=rango(titulo,nivel); ps=P()
        h=[i for i in range(a,b) if ps[i].text=='Referencias' and ps[i].style.name.startswith('Heading')][0]
        lista=[ps[i] for i in range(h+1,b) if ps[i].text.strip()]
        if any(p.text.startswith(plano(z)[:70]) for p in lista): continue
        prev=None
        for j in range(k-1,-1,-1):
            m=[p for p in lista if p.text.startswith(plano(zz[j])[:70])]
            if m: prev=m[0]; break
        if prev is None:
            nuevo_despues(ps[h],z,'First Paragraph'); lista[0].style=d.styles['Body Text']
        else: nuevo_despues(prev,z,'Body Text')
        n+=1
    print(c,'refs',n)
from docx.text.paragraph import Paragraph

_reemplaza=reemplaza
def reemplaza(p,texto):
    if texto.startswith('## '): texto=texto[3:]
    if texto.startswith('> '): texto=texto[2:]
    _reemplaza(p,texto)
from docx.oxml.ns import qn as _qn
from PIL import Image as _Im
def cambia_figura(nombre,png,ancho=None):
    n=0
    for pic in d.element.body.iter(_qn('pic:pic')):
        c=pic.find(_qn('pic:nvPicPr')).find(_qn('pic:cNvPr'))
        if c.get('descr','').endswith('/'+nombre):
            rid=pic.find('.//'+_qn('a:blip')).get(_qn('r:embed'))
            d.part.related_parts[rid]._blob=open(png,'rb').read()
            w,h=_Im.open(png).size
            inl=pic.getparent().getparent().getparent(); ext=inl.find(_qn('wp:extent'))
            cx=ancho or int(ext.get('cx')); cy=round(cx*h/w)
            for e in (ext,pic.find('.//'+_qn('a:ext'))): e.set('cx',str(cx)); e.set('cy',str(cy))
            n+=1
    assert n==1,(nombre,n); return cy
import re as _re
_viejo=viejo
def viejo(c):
    t=_viejo(c)
    return '\n'.join(l for l in t.split('\n') if not l.startswith('|')) if c=='anexos' else t
_open=open
def _filtra(path,*a,**k):
    f=_open(path,*a,**k)
    if str(path).endswith('anexos/chk_X/anexos.md'):
        import io; return io.StringIO('\n'.join(l for l in f.read().split('\n') if not l.startswith('|')))
    return f
open=_open
filas={}; cab=None
for l in open(L+'anexos/chk_X/anexos.md',encoding='utf-8').read().split('\n'):
    m=_re.match(r'\| (\d+)\. ',l)
    if m: filas[int(m.group(1))]=[x.strip() for x in l.strip().strip('|').split('|')]
    elif l.startswith('| Tema |'): cab=[x.strip() for x in l.strip().strip('|').split('|')]
open=_filtra
aplica3('anexos','Anexos','Heading 1')
open=_open
T=[]
C=[('intro','Introducción. El camino'),('conclusion','Conclusión. Volver al núcleo')]
for c,t in C: aplica3(c,t,'Heading 1')
for c,t in C: refs_en_orden(c,t,'Heading 1')
for c,t in T: aplica3(c,t,'Heading 2')
refs_en_orden('anexos','Anexos','Heading 1')
for c,t in T: refs_en_orden(c,t,'Heading 2')
def pon(cel,nuevo):
    if cel.text.strip()==nuevo: return 0
    p=cel.paragraphs[0]
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
    if p.runs: p.runs[0].text=nuevo
    else: p.add_run(nuevo)
    return 1
n=0; ok=False
for tb in d.tables:
    if not tb.rows or 'propuesto' not in tb.rows[0].cells[-1].text: continue
    ok=True
    for j in range(4): n+=pon(tb.rows[0].cells[j],cab[j])
    for row in tb.rows[1:]:
        m=_re.match(r'(\d+)\. ',row.cells[0].text.strip())
        if not m: continue
        f=filas[int(m.group(1))]
        for j in (1,2,3): n+=pon(row.cells[j],f[j])
assert ok
print('celdas',n)

import hashlib as _h, copy as _cp
from PIL import Image as _Im2
from docx.shared import Cm as _Cm
from lxml import etree as _et
def cambia_hash(old,new):
    o=_h.md5(open(old,'rb').read()).hexdigest(); n=0
    for pic in d.element.body.iter(_qn('pic:pic')):
        rid=pic.find('.//'+_qn('a:blip')).get(_qn('r:embed')); part=d.part.related_parts[rid]
        if _h.md5(part.blob).hexdigest()==o:
            part._blob=open(new,'rb').read(); w,h=_Im2.open(new).size
            inl=pic.getparent().getparent().getparent(); ext=inl.find(_qn('wp:extent')); cx=int(ext.get('cx')); cy=round(cx*h/w)
            for e in (ext,pic.find('.//'+_qn('a:ext'))): e.set('cx',str(cx)); e.set('cy',str(cy))
            n+=1
    assert n==1,(old,n)
cambia_hash('/tmp/preguntas_old.png','/home/claude/figuras/nuevas/preguntas.png')
cambia_hash('/tmp/intro_mapa_old.png','/home/claude/recursos/png/intro_mapa.png')
# pies y textos de la figura de las seis preguntas
VIEJO='Seis preguntas para diagnosticar una municipalidad, y la séptima.'; NUEVO='Seis preguntas para diagnosticar una municipalidad, y una más.'
for el in d.element.body.iter():
    for a_,v in list(el.attrib.items()):
        if VIEJO in v: el.set(a_,v.replace('Figura 16. '+VIEJO,'Figura 17. '+NUEVO).replace(VIEJO,NUEVO))
for t in d.element.body.iter(_qn('w:t')):
    if t.text and VIEJO in t.text: t.text=t.text.replace('Figura 16. '+VIEJO,'Figura 17. '+NUEVO).replace(VIEJO,NUEVO)
# tabla modelo de figura con leyenda
modelo=None
for tb in d.element.body.iter(_qn('w:tbl')):
    if any((x.text or '').startswith('. '+NUEVO) for x in tb.iter(_qn('w:t'))): modelo=tb
assert modelo is not None
# el número en caché de la figura de las preguntas pasa a 17
for r in modelo.iter(_qn('w:t')):
    if r.text=='16': r.text='17'
def pic_run(png,ancho_cm=16):
    tmp=d.add_paragraph(); run=tmp.add_run(); run.add_picture(png,width=_Cm(ancho_cm))
    r=run._r; tmp._p.getparent().remove(tmp._p); return r
def figura(png,num,pie,despues):
    tb=_cp.deepcopy(modelo)
    ps=list(tb.iter(_qn('w:p')))
    pimg,pcap=ps[0],ps[1]
    for r in pimg.findall(_qn('w:r')): pimg.remove(r)
    r=pic_run(png); pimg.append(r)
    dp=r.find('.//'+_qn('wp:docPr')); dp.set('descr',f'Figura {num}. {pie}')
    ts=list(pcap.iter(_qn('w:t')))
    ts[1].text=str(num); ts[-1].text='. '+pie
    despues.addnext(tb); return tb
def par_que_empieza(txt,estilo=None):
    k=[p for p in d.paragraphs if p.text.startswith(txt)]
    assert len(k)==1,(txt,len(k)); return k[0]._p
F='/home/claude/medicion/fig/'
figura(F+'med_universo.png',16,'Lo que se mide y lo que corresponde.',par_que_empieza('La sexta es que lo que hoy se mide no abarca'))
figura(F+'anexoA_fila.png',18,'Cómo leer una fila de la matriz del anexo A.',par_que_empieza('Cada tema del libro incluye, antes de su conclusión'))
figura(F+'anexoB_ruta.png',19,'La ruta para aplicar el modelo en una municipalidad.',par_que_empieza('El modelo se aplica en cuatro pasos.'))
# síntesis de los cuadrantes III y IV, después de la portada
for tit,png in (('Cuadrante III. Protección especial','sint_cuadrante3.png'),('Cuadrante IV. Bienestar y entorno','sint_cuadrante4.png')):
    h=[p for p in d.paragraphs if p.text==tit and p.style.name.startswith('Heading')]; assert len(h)==1
    q=h[0]._p.getnext()
    while not list(q.iter(_qn('pic:pic'))): q=q.getnext()
    nuevo=_cp.deepcopy(q)
    for r in nuevo.findall(_qn('w:r')): nuevo.remove(r)
    r=pic_run(F+png); nuevo.append(r)
    r.find('.//'+_qn('wp:docPr')).set('descr','Lo esencial del '+tit.split('.')[0].lower())
    q.addnext(nuevo)
# índice de figuras (texto en caché)
ent=[p for p in d.paragraphs if p.text.startswith('Figura 17. '+NUEVO) and p.style.name=='Normal']
assert len(ent)==1,len(ent)
e17=ent[0]._p
e16=_cp.deepcopy(e17)
for r in e16.findall(_qn('w:r'))[1:]: e16.remove(r)
e16.find('.//'+_qn('w:t')).text='Figura 16. Lo que se mide y lo que corresponde.'
e17.addprevious(e16)
fin=e17.findall(_qn('w:r'))[-1]
prev=e17
for txt in ('Figura 18. Cómo leer una fila de la matriz del anexo A.','Figura 19. La ruta para aplicar el modelo en una municipalidad.'):
    n_=_cp.deepcopy(e16); n_.find('.//'+_qn('w:t')).text=txt; prev.addnext(n_); prev=n_
e17.remove(fin); prev.append(fin)
d.save(fo); print('listo')
# El Tomo II empieza su numeración de figuras en 16: el campo de la primera figura del tomo lleva \r 16.
d2=Document(fo); k=0
for pp in d2.element.body.iter(_qn('w:p')):
    t=''.join(x.text or '' for x in pp.iter(_qn('w:t')))
    if t.startswith('Figura 16.'):
        for it in pp.iter(_qn('w:instrText')):
            if 'SEQ Figura' in it.text: it.text=' SEQ Figura \\r 16 \\* ARABIC '; k+=1
assert k==1,k; d2.save(fo); print('SEQ 16 fijado')
