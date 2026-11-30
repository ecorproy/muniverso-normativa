"""Busca, figura por figura, la posición que deja menos espacio en blanco en una unidad (render real con LibreOffice).
Uso: optimiza_huecos.py entrada.docx salida.docx "Título de la unidad" [rango]"""
import sys, json
sys.path.insert(0, '/home/claude/adenda_scripts')
from sub_cap import *
src, dst, titulo = sys.argv[1:4]; R = int(sys.argv[4]) if len(sys.argv) > 4 else 4
SUELTAS = len(sys.argv) > 5 and sys.argv[5] == 'sueltas'
d = Document(src); L = list(d.element.body); a, b = rango(d, titulo); keep = L[a:b]
def es_fig(e): return bool(e.findall('.//' + qn('wp:extent')))
def es_texto(e): return e.tag == qn('w:p') and not es_fig(e) and sty(e) in ('BodyText', 'FirstParagraph', 'BlockText', 'Compact')
def es_marca(e): return e.tag in (qn('w:bookmarkStart'), qn('w:bookmarkEnd'))
# grupos: figuras consecutivas; un grupo de 4 páginas se divide en dos pares
orden = list(range(len(keep)))
def grupos(orden):
    if SUELTAS: return [[i] for i in orden if es_fig(keep[i])]
    g = []; cur = []
    for pos, i in enumerate(orden):
        e = keep[i]
        if es_fig(e) and sty(e) != 'Heading1' and not (cur and len(cur) == 2 and keep[cur[0]].tag == qn('w:p') and keep[cur[1]].tag == qn('w:p') and e.tag == qn('w:p')):
            cur.append(i)
        else:
            if cur: g.append(cur); cur = []
            if es_fig(e): cur = [i]
    if cur: g.append(cur)
    return g
def costo(orden, tag):
    out = f'/tmp/sub/{tag}.docx'; subdoc(src, titulo, out, orden); bl = blancos(render(out))
    return sum(bl[:-1]), bl
def mover(orden, grp, k):
    """Mueve el grupo k párrafos de texto hacia adelante (k>0) o hacia atrás (k<0); None si cruza algo que no es texto."""
    o = [i for i in orden if i not in grp]; p = orden.index(grp[0])
    # posición de inserción en o
    ins = p
    step = 1 if k > 0 else -1; n = 0; j = ins if k > 0 else ins - 1
    while n < abs(k):
        if j < 0 or j >= len(o): return None
        e = keep[o[j]]
        if es_marca(e): j += step; continue
        if not es_texto(e): return None
        n += 1; j += step
    ins = j if k > 0 else j + 1
    return o[:ins] + grp + o[ins:]
base, bl = costo(orden, 'base'); print('inicial', round(base, 1), [round(x, 1) for x in bl if x > 3])
for gi in range(len(grupos(orden))):
    grp = grupos(orden)[gi]
    mejor = (base, 0, orden)
    for k in [x for x in range(-R, R + 1) if x]:
        o2 = mover(orden, grp, k)
        if o2 is None: continue
        c, _ = costo(o2, 't'); c2 = c + 0.25 * abs(k)
        if c2 < mejor[0] - 0.5: mejor = (c2, k, o2)
    if mejor[1]:
        orden = mejor[2]; base, bl = costo(orden, 'base')
        print('grupo', gi, 'mov', mejor[1], '→', round(base, 1))
print('final', round(base, 1), [round(x, 1) for x in bl if x > 3])
# aplicar el orden al documento completo
for e in keep: d.element.body.remove(e)
ancla = L[b]
for i in orden: ancla.addprevious(keep[i])
d.save(dst)
