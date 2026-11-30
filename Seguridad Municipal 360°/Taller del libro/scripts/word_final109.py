"""final108 -> final109: voto 2026-040747 (Puntarenas, publicidad de las sesiones y presunción de inocencia) en los temas 14 y 16;
transferencias viales y estado de la red (Recio, 2026) en el tema 33. Párrafos y referencias tomados de la fuente compilada."""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi)
def md(u): return open(f'/home/claude/libro/{u}/chk_X/{u}.md').read().split('\n')
def refs(u): return [l for l in open(f'/home/claude/libro/{u}/chk_X/zz_referencias.md').read().split('\n') if l.strip()]
def rango_tema(titulo):
    P = d.paragraphs
    a = [i for i, p in enumerate(P) if p.style.name == 'Heading 2' and p.text.strip() == titulo][0]
    b = next(i for i in range(a + 1, len(P)) if P[i].style.name == 'Heading 1' or (P[i].style.name == 'Heading 2' and re.match(r'^\d+\. ', P[i].text.strip())))
    return P, a, b
def clona(modelo, partes):
    p = copy.deepcopy(modelo._p)
    for ch in list(p):
        if ch.tag != qn('w:pPr'): p.remove(ch)
    for txt, ital in partes:
        r = p.makeelement(qn('w:r'), {})
        if ital:
            rpr = r.makeelement(qn('w:rPr'), {}); rpr.append(rpr.makeelement(qn('w:i'), {})); r.append(rpr)
        t = r.makeelement(qn('w:t'), {}); t.text = txt; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); r.append(t); p.append(r)
    return p
def partes_md(s):
    out = []; ital = False
    for k, seg in enumerate(s.split('*')):
        if seg: out.append((seg, k % 2 == 1))
    return out
def inserta_parrafo(u, titulo, ancla_inicio, nuevo_inicio):
    P, a, b = rango_tema(titulo)
    texto = [l for l in md(u) if l.startswith(nuevo_inicio)]; assert len(texto) == 1, (u, nuevo_inicio)
    anc = [p for p in P[a:b] if p.text.startswith(ancla_inicio)]; assert len(anc) == 1, (u, ancla_inicio, len(anc))
    anc[0]._p.addnext(clona(anc[0], partes_md(texto[0])))
def inserta_ref(u, titulo, inicio_ref):
    R = refs(u); k = [i for i, l in enumerate(R) if l.startswith(inicio_ref)]; assert len(k) == 1
    nueva = R[k[0]]; sig = R[k[0] + 1].replace('*', '') if k[0] + 1 < len(R) else None
    P, a, b = rango_tema(titulo)
    h = [i for i in range(a, b) if P[i].text.strip() == 'Referencias'][0]
    lista = [p for p in P[h + 1:b] if p.text.strip()]
    if any(p.text.startswith(nueva.replace('*', '')[:60]) for p in lista): return
    destino = [p for p in lista if sig and p.text.startswith(sig[:60])]
    if destino: destino[0]._p.addprevious(clona(destino[0], partes_md(nueva)))
    else: lista[-1]._p.addnext(clona(lista[-1], partes_md(nueva)))
# tema 14
inserta_parrafo('t14', '14. Información y transparencia', 'La sesión a la vista debe serlo para todas las personas.', 'La publicidad tiene un límite, y la Sala lo marcó en Puntarenas')
inserta_ref('t14', '14. Información y transparencia', 'Sala Constitucional de la Corte Suprema de Justicia. (2026, 22 de octubre). *Voto N.° 2026-040747')
# tema 16: el párrafo va justo después del subtítulo
P, a, b = rango_tema('16. Intimidad y datos personales')
h = [p for p in P[a:b] if p.style.name == 'Heading 3' or (p.style.name.startswith('Heading') and p.text.strip() == 'La imagen y su difusión')]
h = [p for p in h if p.text.strip() == 'La imagen y su difusión']; assert len(h) == 1
sig = h[0]._p.getnext()
modelo = [p for p in P[a:b] if p._p is sig][0] if any(p._p is sig for p in P[a:b]) else None
texto = [l for l in md('t16') if l.startswith('La intimidad también se juega en el propio Concejo')][0]
h[0]._p.addnext(clona(modelo, partes_md(texto)))
inserta_ref('t16', '16. Intimidad y datos personales', 'Sala Constitucional de la Corte Suprema de Justicia. (2026, 22 de octubre). *Voto N.° 2026-040747')
# tema 33
inserta_parrafo('t33', '33. Espacio público y movilidad', 'La red vial cantonal es uno de los diez servicios que estudia', 'Lo que se mide del dinero vial dice poco')
inserta_ref('t33', '33. Espacio público y movilidad', 'Recio, P. (2026')
d.save(fo); print('listo')
