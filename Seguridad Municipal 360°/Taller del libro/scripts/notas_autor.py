"""Lleva al Word completo las notas al pie que el autor agregó en su Word del Tomo I (capítulo 4), en el mismo punto del texto.
Uso: notas_autor.py docx_autor docx_entrada docx_salida"""
import sys, zipfile, copy, re
from lxml import etree
from docx import Document
from docx.oxml.ns import qn
aut, fi, fo = sys.argv[1:4]
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z = zipfile.ZipFile(aut)
fnA = etree.fromstring(z.read('word/footnotes.xml'))
notasA = {int(f.get(W + 'id')): f for f in fnA.findall(W + 'footnote') if int(f.get(W + 'id')) > 0}
bodyA = etree.fromstring(z.read('word/document.xml')).find(W + 'body')
anclas = []
for p in bodyA.iter(W + 'p'):
    txt = ''
    for el in p.iter():
        if el.tag == W + 't': txt += el.text or ''
        if el.tag == W + 'footnoteReference': anclas.append((int(el.get(W + 'id')), txt))
d = Document(fi)
fpart = [r.target_part for r in d.part.rels.values() if r.reltype.endswith('/footnotes')][0]
fx = etree.fromstring(fpart.blob)
ids = [int(f.get(W + 'id')) for f in fx.findall(W + 'footnote')]
nid = max(ids + [0]) + 1
# letras de Sala Primera 2026 únicas en el capítulo (orden por número de resolución)
CAMBIOS = {6: [('2026a, considerando VI; 2026b', '2026b, considerando VI; 2026e'), ('(2026a, 29 de octubre)', '(2026b, 29 de octubre)'), ('(2026b, 12 de noviembre). Resolución N.º 001807', '(2026e, 12 de noviembre). Resolución N.º 001807')],
           7: [('2026a, considerandos V y VI; 2026b, considerando V', '2026c, considerandos V y VI; 2026d, considerando V'), ('(2026a, 12 de noviembre). Resolución N.º 001803', '(2026c, 12 de noviembre). Resolución N.º 001803'), ('(2026b, 12 de noviembre). Resolución N.º 001805', '(2026d, 12 de noviembre). Resolución N.º 001805')],
           10: [('(2025a, 2025b, 2026)', '(2025a, 2025b, 2026a)'), ('(2026, 22 de octubre). Resolución N.º 001668', '(2026a, 22 de octubre). Resolución N.º 001668')]}
def corrige_texto(nota, pares):
    ts = list(nota.iter(W + 't')); full = ''.join(t.text or '' for t in ts)
    for a, b in pares:
        assert full.count(a) == 1, (a, full.count(a)); full = full.replace(a, b)
    # reescribir: todo el texto en el primer t de texto, conservando el run del número de nota
    ts[0].text = full; ts[0].set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    for t in ts[1:]: t.text = ''
def run_ref(nid):
    r = etree.Element(W + 'r'); rpr = etree.SubElement(r, W + 'rPr'); st = etree.SubElement(rpr, W + 'rStyle'); st.set(W + 'val', 'FootnoteReference')
    fr = etree.SubElement(r, W + 'footnoteReference'); fr.set(W + 'id', str(nid)); return r
log = []
for idA, txt in anclas:
    nota = copy.deepcopy(notasA[idA])
    for ps in nota.iter(W + 'pStyle'):
        if ps.get(W + 'val') == 'Textonotapie': ps.set(W + 'val', 'FootnoteText')
    for rs in nota.iter(W + 'rStyle'):
        if rs.get(W + 'val') == 'Refdenotaalpie': rs.set(W + 'val', 'FootnoteReference')
    for rf in list(nota.iter(W + 'rFonts')): rf.getparent().remove(rf)
    if idA in CAMBIOS:
        # el primer run lleva footnoteRef; el texto empieza después
        ts = [t for t in nota.iter(W + 't')]
        full = ''.join(t.text or '' for t in ts)
        for a, b in CAMBIOS[idA]:
            assert full.count(a) == 1, (idA, a, full.count(a)); full = full.replace(a, b)
        ts[0].text = full; ts[0].set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        for t in ts[1:]: t.text = ''
    nota.set(W + 'id', str(nid))
    # ancla en el Word nuevo
    cola = txt[-55:]
    cand = [p for p in d.element.body.iter(qn('w:p')) if cola in ''.join(t.text or '' for t in p.iter(qn('w:t')))]
    assert len(cand) == 1, (idA, cola, len(cand))
    p = cand[0]; full = ''.join(t.text or '' for t in p.iter(qn('w:t'))); fin = full.index(cola) + len(cola)
    pos = 0; hecho = False
    for r in list(p.iter(qn('w:r'))):
        ts = r.findall(qn('w:t'))
        if len(ts) != 1: 
            pos += sum(len(t.text or '') for t in ts); continue
        t = ts[0]; s = t.text or ''
        if pos + len(s) >= fin:
            k = fin - pos
            if k < len(s):
                r2 = copy.deepcopy(r); r2.find(qn('w:t')).text = s[k:]; r2.find(qn('w:t')).set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                t.text = s[:k]; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); r.addnext(r2)
            r.addnext(run_ref(nid)); hecho = True; break
        pos += len(s)
    assert hecho, idA
    fx.append(nota); log.append((idA, nid, cola[-35:])); nid += 1
fpart._blob = etree.tostring(fx, xml_declaration=True, encoding='UTF-8', standalone=True)
d.save(fo)
for l in log: print(*l)
