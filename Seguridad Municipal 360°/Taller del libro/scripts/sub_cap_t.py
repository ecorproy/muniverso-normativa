"""Herramientas: extraer una unidad del Word completo a un docx aparte, renderizarlo y medir huecos."""
import subprocess, os, glob, numpy as np, copy
from PIL import Image
from docx import Document
from docx.oxml.ns import qn
def T(e): return ''.join(t.text or '' for t in e.iter(qn('w:t')))
def sty(e):
    s = e.find(qn('w:pPr') + '/' + qn('w:pStyle')); return s.get(qn('w:val')) if s is not None else ''
def rango(d, titulo):
    L = list(d.element.body)
    h1 = [k for k, e in enumerate(L) if sty(e) in ('Heading1', 'Ttulo1') and T(e).strip() == titulo]
    if h1:
        a = h1[0]; b = next(k for k in range(a + 1, len(L)) if sty(L[k]) in ('Heading1', 'Ttulo1') or L[k].tag == qn('w:sectPr'))
        return a, b
    import re
    a = [k for k, e in enumerate(L) if sty(e) in ('Heading2', 'Ttulo2') and T(e).strip() == titulo][0]
    b = next(k for k in range(a + 1, len(L)) if sty(L[k]) in ('Heading1', 'Ttulo1') or L[k].tag == qn('w:sectPr')
             or (sty(L[k]) in ('Heading2', 'Ttulo2') and re.match(r'^\d+\. ', T(L[k]).strip())))
    return a, b
def subdoc(src, titulo, out, orden=None):
    d = Document(src); L = list(d.element.body); a, b = rango(d, titulo)
    keep = L[a:b]
    if orden is not None: keep = [keep[i] for i in orden]
    for e in L:
        if e.tag != qn('w:sectPr'): d.element.body.remove(e)
    sp = d.element.body.find(qn('w:sectPr'))
    for e in keep: sp.addprevious(e)
    d.save(out)
def render(docx):
    od = os.path.dirname(docx)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', od, docx], capture_output=True, timeout=600)
    return docx[:-5] + '.pdf'
def blancos(pdf):
    dd = pdf + '_r'; subprocess.run(['rm', '-rf', dd]); os.makedirs(dd)
    subprocess.run(['pdftoppm', '-r', '12', '-gray', pdf, dd + '/p'], check=True)
    out = []
    for f in sorted(glob.glob(dd + '/p-*.pgm')):
        a = np.array(Image.open(f)); h, w = a.shape
        body = a[int(h * .08):int(h * .88), int(w * .1):int(w * .9)]; rows = np.where((body < 200).sum(1) > 0)[0]
        out.append(0 if not len(rows) else (body.shape[0] - rows[-1]) / body.shape[0] * 22.35)
    return out
