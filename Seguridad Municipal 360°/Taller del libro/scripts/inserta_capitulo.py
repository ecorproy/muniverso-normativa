"""Inserta en el Word un capítulo completo tomado del constructor (chk_X): cuerpo y referencias.
Uso: inserta_capitulo.py entrada.docx salida.docx cuerpo.md zz_referencias.md "título del encabezado ante el cual se inserta" [nivel]
nivel 1 (por defecto): el título del .md (#) va como Heading 1 y las secciones (##) como Heading 2, igual que la conclusión.
Las plantillas de estilo se clonan de la conclusión («Conclusión. Volver al núcleo») para que el formato sea idéntico."""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
XS = '{http://www.w3.org/XML/1998/namespace}space'
fi, fo, mdp, refp, ancla = sys.argv[1:6]; nivel = int(sys.argv[6]) if len(sys.argv) > 6 else 1
d = Document(fi); P = d.paragraphs
ic = next(i for i, p in enumerate(P) if p.text == ('Conclusión. Volver al núcleo' if nivel == 1 else '36. Economía local y reparto de la riqueza'))
tpl = {'h1': P[ic]}
H2 = 'Heading 2' if nivel == 1 else 'Heading 3'
for k in range(ic + 1, ic + 400):
    s = P[k].style.name
    if s == H2 and 'h2' not in tpl: tpl['h2'] = P[k]
    if s == 'First Paragraph' and 'fp' not in tpl: tpl['fp'] = P[k]
    if s == 'Body Text' and 'bt' not in tpl: tpl['bt'] = P[k]
    if s == 'Referencia' and 'rf' not in tpl: tpl['rf'] = P[k]
    if len(tpl) == 5: break
assert len(tpl) == 5, tpl.keys()
ia = [i for i, p in enumerate(P) if p.text.strip() == ancla]; assert len(ia) == 1, (ancla, len(ia)); destino = P[ia[0]]._p


def nuevo(clave, texto):
    el = copy.deepcopy(tpl[clave]._p)
    for x in list(el):
        if x.tag != qn('w:pPr'): el.remove(x)
    base = tpl[clave].runs[0]._r if tpl[clave].runs else None
    for i, trozo in enumerate(re.split(r'\*([^*]+)\*', texto)):
        if not trozo: continue
        r = copy.deepcopy(base) if base is not None else el.makeelement(qn('w:r'), {})
        for t in r.findall(qn('w:t'))[0:]: r.remove(t)
        for x in r.findall(qn('w:drawing')) + r.findall(qn('w:br')) + r.findall(qn('w:tab')): r.remove(x)
        rpr = r.find(qn('w:rPr'))
        if rpr is not None:
            for x in rpr.findall(qn('w:i')) + rpr.findall(qn('w:b')): rpr.remove(x)
        if i % 2 == 1:
            if rpr is None:
                rpr = r.makeelement(qn('w:rPr'), {}); r.insert(0, rpr)
            rpr.append(rpr.makeelement(qn('w:i'), {}))
        t = r.makeelement(qn('w:t'), {}); t.text = trozo; t.set(XS, 'preserve'); r.append(t); el.append(r)
    return el


salida = []; prev_h = True
for linea in open(mdp, encoding='utf-8').read().split('\n'):
    linea = linea.rstrip()
    if not linea: continue
    if linea.startswith('# '): salida.append(nuevo('h1', linea[2:])); prev_h = True
    elif linea.startswith('## '): salida.append(nuevo('h2', linea[3:])); prev_h = True
    else: salida.append(nuevo('fp' if prev_h else 'bt', linea)); prev_h = False
refs = [l.rstrip() for l in open(refp, encoding='utf-8').read().split('\n') if l.strip()]
assert refs[0] == '## Referencias'
if len(refs) > 1:
    salida.append(nuevo('h2', 'Referencias'))
    for l in refs[1:]: salida.append(nuevo('rf', l))
for el in salida: destino.addprevious(el)
d.save(fo); print('insertados', len(salida), 'párrafos antes de', ancla)
