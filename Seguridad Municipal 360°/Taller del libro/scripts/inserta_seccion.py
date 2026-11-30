"""Inserta en un tema del Word una sección nueva (## título y sus párrafos) tomada del constructor (chk_X).
Uso: inserta_seccion.py entrada.docx salida.docx cuerpo.md "título de la unidad" "título de la sección nueva" "título de la sección ante la cual se inserta"
Clona el encabezado y los párrafos de la propia unidad, para que el formato sea el de sus demás secciones."""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
XS = '{http://www.w3.org/XML/1998/namespace}space'
fi, fo, mdp, unidad, seccion, ancla = sys.argv[1:7]
d = Document(fi); P = d.paragraphs
u = [i for i, p in enumerate(P) if p.text.strip() == unidad and p.style.name.startswith('Heading')]; assert len(u) == 1, len(u); u = u[0]
nivel_u = P[u].style.name
fin = next(k for k in range(u + 1, len(P)) if P[k].style.name.startswith('Heading') and P[k].style.name <= nivel_u)
tpl = {}
for k in range(u + 1, fin):
    s = P[k].style.name
    if s.startswith('Heading') and s > nivel_u and 'h' not in tpl: tpl['h'] = P[k]
    if s == 'First Paragraph' and 'fp' not in tpl: tpl['fp'] = P[k]
    if s == 'Body Text' and 'bt' not in tpl and P[k].runs: tpl['bt'] = P[k]
tpl.setdefault('fp', tpl.get('bt')); assert len(tpl) == 3 and tpl['fp'] is not None, tpl.keys()
bq = next((q for q in P if q.style.name == 'Block Text' and q.runs), None)
if bq is not None: tpl['bq'] = bq
ia = [k for k in range(u + 1, fin) if P[k].text.strip() == ancla and P[k].style.name == tpl['h'].style.name]; assert len(ia) == 1, (ancla, len(ia))
destino = P[ia[0]]._p


def nuevo(clave, texto):
    el = copy.deepcopy(tpl[clave]._p)
    for x in list(el):
        if x.tag != qn('w:pPr'): el.remove(x)
    base = tpl[clave].runs[0]._r
    for i, trozo in enumerate(re.split(r'\*([^*]+)\*', texto)):
        if not trozo: continue
        r = copy.deepcopy(base)
        for x in r.findall(qn('w:t')) + r.findall(qn('w:drawing')) + r.findall(qn('w:br')) + r.findall(qn('w:tab')): r.remove(x)
        rpr = r.find(qn('w:rPr'))
        if rpr is not None:
            for x in rpr.findall(qn('w:i')) + rpr.findall(qn('w:b')): rpr.remove(x)
        if i % 2 == 1:
            if rpr is None:
                rpr = r.makeelement(qn('w:rPr'), {}); r.insert(0, rpr)
            rpr.append(rpr.makeelement(qn('w:i'), {}))
        t = r.makeelement(qn('w:t'), {}); t.text = trozo; t.set(XS, 'preserve'); r.append(t); el.append(r)
    return el


lineas = open(mdp, encoding='utf-8').read().split('\n')
i0 = lineas.index('## ' + seccion)
bloque = []
for l in lineas[i0 + 1:]:
    if l.startswith('## '): break
    if l.strip(): bloque.append(l.rstrip())
salida = [nuevo('h', seccion)] + [nuevo('bq', l[2:]) if l.startswith('> ') else nuevo('fp' if k == 0 else 'bt', l) for k, l in enumerate(bloque)]
for el in salida: destino.addprevious(el)
d.save(fo); print('sección insertada:', seccion, len(bloque), 'párrafos')
