"""Cierra huecos de página causados por figuras (29-11-2026).
Uso: huecos_v2.py entrada.docx salida.docx tomoI.pdf tomoII.pdf
Detecta en los PDF de los tomos las páginas con más del 18 % en blanco cuya página siguiente empieza con una figura
(no las de fin de tema o capítulo), ubica la figura en el Word completo y aplica una de tres operaciones:
  1) adelantar texto: los párrafos que siguen a la figura pasan antes de ella hasta llenar el hueco;
  2) adelantar la figura: se coloca antes de los últimos párrafos de la página, si con ellos cabe;
  3) reducir la figura (no menos del 88 %, y nunca las figuras ya ajustadas a letra mínima)."""
import sys, re, subprocess, json, numpy as np
from PIL import Image
from docx import Document
from docx.oxml.ns import qn
fi, fo, *pdfs = sys.argv[1:]
PAG = 22.35; LIN = 0.6; ESP = 0.21; CPL = 92
PROTEGIDAS = ('c4_proceso', 'c4_contraste', 'celula')
def norm(s): return re.sub(r'(\d)- (\d)', r'\1-\2', re.sub(r'\s+', ' ', s)).strip()
def huecos(pdf):
    import tempfile, glob, os
    dd = tempfile.mkdtemp(); subprocess.run(['pdftoppm', '-r', '12', '-gray', pdf, dd + '/p'], check=True)
    txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
    imgs = set(int(l.split()[0]) for l in subprocess.run(['pdfimages', '-list', pdf], capture_output=True, text=True).stdout.splitlines()[2:])
    out = []
    for f in sorted(glob.glob(dd + '/p-*.pgm')):
        p = int(f.split('-')[-1][:-4]); a = np.array(Image.open(f)); h, w = a.shape
        body = a[int(h * .08):int(h * .88), int(w * .1):int(w * .9)]; rows = np.where((body < 200).sum(1) > 0)[0]
        if not len(rows): continue
        blank = (body.shape[0] - rows[-1]) / body.shape[0]
        if blank < 0.18 or p + 1 not in imgs or p >= len(txt): continue
        lines = [l.strip() for l in txt[p - 1].splitlines() if l.strip() and not l.strip().isdigit()]
        if not lines: continue
        out.append(dict(p=p, gap=blank * PAG, snip=' '.join(lines[-2:]), pdf=pdf))
    return out
d = Document(fi); B = d.element.body
def T(e): return norm(''.join(t.text or '' for t in e.iter(qn('w:t'))))
def sty(e):
    s = e.find(qn('w:pPr') + '/' + qn('w:pStyle')); return s.get(qn('w:val')) if s is not None else ''
def es_fig(e): return bool(e.findall('.//' + qn('wp:extent')))
def es_texto(e): return e.tag == qn('w:p') and not es_fig(e) and sty(e) in ('BodyText', 'FirstParagraph', 'Compact', 'BlockText') and e.find('.//' + qn('w:pageBreakBefore')) is None
def alto(e): return -(-max(1, len(T(e))) // CPL) * LIN + ESP
def alto_fig(e): return max(int(x.get('cy')) for x in e.findall('.//' + qn('wp:extent'))) / 360000 + (1.4 if e.tag == qn('w:tbl') else 0.3)
def nombre(e):
    r = e.find('.//' + qn('a:blip')).get(qn('r:embed')); return d.part.related_parts[r].partname
def protegida(e):
    descr = ' '.join(x.get('descr', '') + x.get('name', '') for x in e.iter(qn('wp:docPr')))
    return any(k in descr for k in PROTEGIDAS) or alto_fig(e) > 19
log = []
import os
EXCL = [tuple(x.split(':')) for x in os.environ.get('EXCLUIR', '').split(',') if x]  # pdf_indice:desde-hasta
def excluida(g):
    for i, r in EXCL:
        a, b = map(int, r.split('-'))
        if pdfs[int(i)] == g['pdf'] and a <= g['p'] <= b: return True
    return False
for g in [x for pdf in pdfs for x in huecos(pdf) if not excluida(x)]:
    L = list(B); sn = norm(g['snip'])
    idx = [k for k, e in enumerate(L) if sn[-45:] in T(e)]
    if len(idx) != 1:
        sn2 = norm(g['snip'].split('  ')[-1]) if '  ' in g['snip'] else sn
        # unión de dos párrafos: buscar el final en un párrafo y el comienzo en el anterior
        last = norm(g['snip'])[-25:]
        idx = [k for k, e in enumerate(L) if T(e).endswith(last) or (len(last) > 8 and last in T(e))]
        if len(idx) > 1:
            first = norm(g['snip'])[:25]
            idx = [k for k in idx if first in T(L[k]) or (k > 0 and first in T(L[k - 1]))]
    if len(idx) != 1: log.append((g['p'], 'no ubicado', sn)); continue
    j = idx[0]; f = next((k for k in range(j + 1, min(j + 4, len(L))) if es_fig(L[k])), None)
    if f is None: log.append((g['p'], 'sin figura', sn)); continue
    fig = L[f]; gap = g['gap']; h = alto_fig(fig)
    # 1) adelantar texto
    cum = 0; mover = []; k = f + 1
    while k < len(L) and es_texto(L[k]) and cum + alto(L[k]) <= gap - 0.4: cum += alto(L[k]); mover.append(L[k]); k += 1
    if mover and gap - cum < 0.3 * PAG:
        for e in mover: fig.addprevious(e)
        log.append((g['p'], f'texto +{len(mover)}', round(gap, 1))); continue
    # 2) adelantar la figura
    cum = 0; n = 0; k = j
    while k >= 0 and es_texto(L[k]) and n < 4 and gap + cum < h + 0.4: cum += alto(L[k]); n += 1; k -= 1
    if n and gap + cum >= h + 0.4 and n <= 3:
        L[j - n + 1].addprevious(fig); log.append((g['p'], f'figura -{n}', round(gap, 1))); continue
    # 2b) adelantar texto aunque el último párrafo se parta entre páginas
    cum = 0; mover2 = []; k = f + 1
    while k < len(L) and es_texto(L[k]) and cum < gap and len(mover2) < 4: cum += alto(L[k]); mover2.append(L[k]); k += 1
    if mover2 and cum >= gap:
        for e in mover2: fig.addprevious(e)
        log.append((g['p'], f'texto +{len(mover2)} (partido)', round(gap, 1))); continue
    # 3) reducir
    if not protegida(fig) and (gap - 0.5) / h >= 0.88:
        s = min(0.97, (gap - 0.5) / h)
        for ext in fig.iter(qn('wp:extent')):
            cx, cy = int(ext.get('cx')), int(ext.get('cy')); ext.set('cx', str(int(cx * s))); ext.set('cy', str(int(cy * s)))
        for ext in fig.iter(qn('a:ext')):
            if ext.get('cx'): ext.set('cx', str(int(int(ext.get('cx')) * s))); ext.set('cy', str(int(int(ext.get('cy')) * s)))
        log.append((g['p'], f'escala {s:.2f}', round(gap, 1))); continue
    cum = 0; n = 0; k = j
    while k >= 0 and es_texto(L[k]) and n < 7 and gap + cum < h + 0.4: cum += alto(L[k]); n += 1; k -= 1
    if n and gap + cum >= h + 0.4:
        L[j - n + 1].addprevious(fig); log.append((g['p'], f'figura -{n} (amplio)', round(gap, 1))); continue
    if mover:
        for e in mover: fig.addprevious(e)
        log.append((g['p'], f'texto +{len(mover)} (parcial)', round(gap, 1))); continue
    log.append((g['p'], 'sin solución', round(gap, 1), round(h, 1), sn[:40]))
d.save(fo)
for l in log: print(*l)
