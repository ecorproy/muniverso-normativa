"""Llena el blanco que queda antes de una figura adelantando texto que viene después de ella (párrafos enteros y, si hace falta,
la primera parte de un párrafo cortada en un final de oración). Se verifica con render real de la unidad (LibreOffice con métricas de Georgia).
Uso: llenar_huecos.py entrada.docx salida.docx "Título de la unidad" [umbral_cm]"""
import sys, re, copy, subprocess
sys.path.insert(0, '/home/claude/adenda_scripts')
from sub_cap_t import *
src, dst, titulo = sys.argv[1:4]; UMBRAL = float(sys.argv[4]) if len(sys.argv) > 4 else 3.5
SEG = 1.2   # margen de seguridad para diferencias de compaginación con Word (cm)
LH = 0.58; CPL = 74; SP = 0.21
d = Document(src)
def lista():
    L = list(d.element.body); a, b = rango(d, titulo); return L, a, b
def es_fig(e): return bool(e.findall('.//' + qn('wp:extent')))
def es_texto(e): return e.tag == qn('w:p') and not es_fig(e) and sty(e) in ('BodyText', 'FirstParagraph', 'Compact') and T(e).strip()
def alto(txt): return -(-len(txt) // CPL) * LH + SP
def render_unidad(tag):
    out = f'/tmp/sub/ll_{tag}.docx'; d.save('/tmp/sub/ll_full.docx'); subdoc('/tmp/sub/ll_full.docx', titulo, out)
    pdf = render(out); bl = blancos(pdf)
    txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
    imgs = set(int(l.split()[0]) for l in subprocess.run(['pdfimages', '-list', pdf], capture_output=True, text=True).stdout.splitlines()[2:])
    return bl, txt, imgs
def norm(s): return re.sub(r'(\d)- (\d)', r'\1-\2', re.sub(r'\s+', ' ', s)).strip()
def ubica(txt_pag):
    lines = [l.strip() for l in txt_pag.splitlines() if l.strip() and not l.strip().isdigit()]
    if not lines: return None
    sn = norm(' '.join(lines[-2:]))[-40:]
    L, a, b = lista()
    hits = [k for k in range(a, b) if sn[-25:] in norm(T(L[k]))]
    return hits[-1] if hits else None
def partir(p, off):
    """Corta el párrafo p en el carácter off; devuelve el párrafo nuevo con el resto (se inserta después de p)."""
    nuevo = copy.deepcopy(p)
    for ch in list(nuevo):
        if ch.tag != qn('w:pPr'): nuevo.remove(ch)
    pos = 0; mover = []; cortado = False
    for ch in list(p):
        if ch.tag == qn('w:pPr'): continue
        t = ''.join(x.text or '' for x in ch.iter(qn('w:t')))
        if cortado: mover.append(ch); continue
        if pos + len(t) <= off: pos += len(t); continue
        if ch.tag != qn('w:r') or len(ch.findall(qn('w:t'))) != 1: return None
        k = off - pos; tt = ch.find(qn('w:t'))
        dos = copy.deepcopy(ch); dos.find(qn('w:t')).text = t[k:].lstrip(); dos.find(qn('w:t')).set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        tt.text = t[:k].rstrip(); tt.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        mover.append(dos); cortado = True; pos += len(t)
    if not cortado: return None
    for ch in mover:
        if ch.getparent() is p: p.remove(ch)
        nuevo.append(ch)
    p.addnext(nuevo); return nuevo
def cortes(txt):
    return [m.end() for m in re.finditer(r'[.;:](?=\s+[A-ZÁÉÍÓÚ«"(])', txt)]
log = []; hechos = set(); d.save('/tmp/sub/ll_prev.docx')
for vuelta in range(30):
    bl, pages, imgs = render_unidad('v')
    cand = None
    for p in range(1, len(bl)):
        if bl[p - 1] >= UMBRAL and (p + 1) in imgs and p not in hechos:
            j = ubica(pages[p - 1])
            if j is None: continue
            L, a, b = lista()
            f = next((k for k in range(j + 1, min(j + 5, b)) if es_fig(L[k])), None)
            if f is None: continue
            cand = (p, j, f); break
    if not cand: break
    p, j, f = cand; L, a, b = lista(); gap = bl[p - 1]
    g = f
    while g + 1 < b and (es_fig(L[g + 1]) or not T(L[g + 1]).strip() and L[g + 1].tag == qn('w:p') and not es_fig(L[g + 1]) and g + 2 < b and es_fig(L[g + 2])): g += 1
    fig = L[f]; resto = gap - SEG; mov = []; k = g + 1
    while k < b and es_texto(L[k]) and alto(T(L[k])) <= resto: resto -= alto(T(L[k])); mov.append(L[k]); k += 1
    parte = None
    if resto > 1.6 and k < b and es_texto(L[k]):
        txt = T(L[k]); lineas = int((resto - SP) / LH); lim = lineas * CPL - 10
        cs = [c for c in cortes(txt) if c <= lim and c >= 40 and len(txt) - c >= 40]
        if cs:
            nuevo = partir(L[k], cs[-1])
            if nuevo is not None: parte = L[k]
    if not mov and parte is None:
        # adelantar la figura (y su grupo) antes de los últimos párrafos de la página
        grupo = L[f:g + 1]; mejor = None
        for n in range(1, 6):
            if f - n < a + 1 or not es_texto(L[f - n]) : break
            d.save('/tmp/sub/ll_try.docx')
            for e in grupo: L[f - n].addprevious(e)
            bl2, _, _ = render_unidad('w')
            ok = bl2[p - 1] < gap - 1.5 and sum(bl2[:p + 2]) < sum(bl[:p + 2]) - 0.5
            d = Document('/tmp/sub/ll_try.docx'); L, a, b = lista()
            if ok: mejor = n; break
        if mejor:
            L, a, b = lista(); grupo = L[f:g + 1]
            for e in grupo: L[f - mejor].addprevious(e)
            d.save('/tmp/sub/ll_prev.docx'); log.append((p, round(gap, 1), f'figura adelantada {mejor} párrafos'))
        else: log.append((p, round(gap, 1), 'sin solución'))
        hechos.add(p); continue
    for e in mov + ([parte] if parte is not None else []): fig.addprevious(e)
    bl2, _, _ = render_unidad('w')
    log.append((p, round(gap, 1), f'{len(mov)} párrafos' + (' + parte' if parte is not None else ''), round(sum(bl[:-1]), 1), '→', round(sum(bl2[:-1]), 1)))
    if not (bl2[p - 1] < gap - 1.5 and sum(bl2[:p + 2]) < sum(bl[:p + 2]) - 0.5):
        # revertir
        d = Document('/tmp/sub/ll_prev.docx'); log[-1] += ('revertido',); hechos.add(p); continue
    d.save('/tmp/sub/ll_prev.docx')
    hechos.add(p)
d.save(dst)
for l in log: print(*l)
