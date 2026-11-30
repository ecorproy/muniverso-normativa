"""Word final105 -> final106.
1) Ediciones del autor hechas en su Word del Tomo I (artículo 169 constitucional; coma; «a mi juicio»).
2) Capítulo 4: vocabulario de procesos y ficha de proceso (Arias Coello, s. f.) y su referencia.
3) Listas de referencias en estilo «Referencia»: 10 pt, interlineado sencillo, sangría francesa (APA).
4) Índice de figuras como texto fijo (sin campo TOC que Word reconstruya)."""
import sys, copy
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi)
def un_run(texto, a, b):
    hits = [r for p in d.paragraphs for r in p.runs if a in r.text]
    assert len(hits) == 1, (a[:50], len(hits)); hits[0].text = hits[0].text.replace(a, b)
un_run(texto=None, a='el artículo 169 le encarga también', b='el artículo 169 constitucional le encarga también')
un_run(None, 'Vida, Dignidad, Protección especial y Bienestar y entorno, reúnen', 'Vida, Dignidad, Protección especial y Bienestar y entorno reúnen')
un_run(None, 'lo que a su juicio excede el límite', 'lo que a mi juicio excede el límite')
md = open('/home/claude/libro/cap04/chk_X/cap04.md').read().split('\n')
voc = [l for l in md if l.startswith('Conviene fijar el vocabulario')]; assert len(voc) == 1 and '*' not in voc[0]
FICHA = (' La ficha es un documento normalizado que resume el proceso: su propietario y su misión; su alcance, con la actividad en que empieza, lo que incluye '
         'y aquella en que termina; las entradas y sus proveedores; las salidas y sus destinatarios; las inspecciones; las variables de control; los indicadores, '
         'y los registros que deja (Arias Coello, s. f., p. 22).')
assert FICHA.strip() in open('/home/claude/libro/cap04/chk_X/cap04.md').read()
def clona_texto(modelo, texto):
    p = copy.deepcopy(modelo._p)
    rs = p.findall(qn('w:r'))
    for r in rs[1:]: p.remove(r)
    for h in p.findall(qn('w:hyperlink')): p.remove(h)
    r = rs[0]
    for x in r.findall(qn('w:t'))[1:]: r.remove(x)
    rpr = r.find(qn('w:rPr'))
    if rpr is not None: r.remove(rpr)
    t = r.find(qn('w:t')); t.text = texto; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return p
P = d.paragraphs
base = [p for p in P if p.text.startswith('La administración pública ha adaptado esa definición')]; assert len(base) == 1
base[0]._p.addnext(clona_texto(base[0], voc[0]))
un_run(None, 'la ficha de cada proceso es la fuente más fiel para describirlos.', 'la ficha de cada proceso es la fuente más fiel para describirlos.' + FICHA)
# referencia de Arias Coello en la lista del capítulo 4, antes de Beltrán Sanz
P = d.paragraphs
h4 = [i for i, p in enumerate(P) if p.style.name == 'Heading 1' and p.text.strip() == '4. La persona en el centro'][0]
bel = [p for p in P[h4:] if p.text.startswith('Beltrán Sanz, J., Carmona Calvo')][0]
nuevo = clona_texto(bel, 'Arias Coello, A. (s. f.). ')
r0 = nuevo.findall(qn('w:r'))[0]
for txt, ital in (('Unidad didáctica 3: La gestión de los procesos', True), (' [Material didáctico]. Facultad de Ciencias de la Documentación.', False)):
    r = copy.deepcopy(r0); r.find(qn('w:t')).text = txt
    if ital:
        rpr = r.makeelement(qn('w:rPr'), {}); rpr.append(rpr.makeelement(qn('w:i'), {})); r.insert(0, rpr)
    nuevo.append(r)
bel._p.addprevious(nuevo)
# estilo de referencias
if 'Referencia' not in [s.name for s in d.styles]:
    st = d.styles.add_style('Referencia', WD_STYLE_TYPE.PARAGRAPH); st.base_style = d.styles['Body Text']
    st.font.size = Pt(10); pf = st.paragraph_format
    pf.line_spacing = 1.0; pf.space_before = Pt(0); pf.space_after = Pt(4); pf.left_indent = Cm(1.27); pf.first_line_indent = Cm(-1.27)
st = d.styles['Referencia']; n = 0; dentro = False
for p in d.paragraphs:
    if p.style.name.startswith('Heading'):
        dentro = p.text.strip() == 'Referencias'; continue
    if dentro and p.text.strip(): p.style = st; n += 1
print('referencias con estilo nuevo:', n)
# índice de figuras: quitar el campo y dejar el texto
P = d.paragraphs
hf = [i for i, p in enumerate(P) if p.text.strip() == 'Índice de figuras' and p.style.name.startswith('Heading')]
if hf:
    i0 = hf[0]
    for p in P[i0 + 1:]:
        if p.style.name.startswith('Heading'): break
        for r in list(p._p.findall(qn('w:r'))):
            if r.find(qn('w:fldChar')) is not None or r.find(qn('w:instrText')) is not None: p._p.remove(r)
d.save(fo); print('listo')
