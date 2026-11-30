"""final125 -> final126: «municipio» en sentido costarricense; nota de vocabulario y Solís Salazar et al. (2019) en el capítulo 2."""
import sys, copy
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
fi, fo = sys.argv[1:3]; d = Document(fi)
CAMBIOS = [('conforme al plan vial quinquenal de cada municipio', 'conforme al plan vial quinquenal de cada municipalidad'),
           ('el Ministerio coordine con los municipios para que', 'el Ministerio coordine con las municipalidades para que'),
           ('la prestan los ochenta y cuatro municipios', 'la prestan las ochenta y cuatro municipalidades'),
           ('obliga a cada municipio a aplicar', 'obliga a cada municipalidad a aplicar'),
           ('cada municipio debe aplicar', 'cada municipalidad debe aplicar'),
           ('convenios con otros municipios', 'convenios con otras municipalidades'),
           ('competencia exclusiva del municipio', 'competencia exclusiva de la municipalidad'),
           ('extrae la consecuencia para el municipio:', 'extrae la consecuencia para la municipalidad:'),
           ('En 2018, un municipio de Michigan demandó', 'En 2018, el gobierno local de Long Lake, en Michigan, demandó'),
           ('sin el dron el municipio difícilmente', 'sin el dron el gobierno local difícilmente'),
           ('porque el municipio solo pedía', 'porque el gobierno local solo pedía')]
for a, b in CAMBIOS:
    n = 0
    for p in d.paragraphs:
        if a in p.text:
            hit = [r for r in p.runs if a in r.text]; assert hit, ('frase partida entre runs', a)
            hit[0].text = hit[0].text.replace(a, b); n += 1
    assert n == 1, (a, n)
md = open('/home/claude/libro/cap02/chk_X/all.md').read().split('\n')
nuevo = [l for l in md if l.startswith('Antes de leerlos conviene una precisión')][0]
ps = [p for p in d.paragraphs if p.text.startswith('La doctrina extranjera completa el cuadro.')]; assert len(ps) == 1; p = ps[0]
np_ = copy.deepcopy(p._p)
for ch in list(np_):
    if ch.tag != qn('w:pPr'): np_.remove(ch)
base = copy.deepcopy(p.runs[0]._r)
for x in base.findall(qn('w:rPr')): base.remove(x)
for x in base.findall(qn('w:t'))[1:]: base.remove(x)
for k, seg in enumerate(nuevo.split('*')):
    if not seg: continue
    r = copy.deepcopy(base)
    if k % 2:
        rp = r.makeelement(qn('w:rPr'), {}); rp.append(rp.makeelement(qn('w:i'), {})); r.insert(0, rp)
    t = r.find(qn('w:t')); t.text = seg; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); np_.append(r)
p._p.addnext(np_)
d.save(fo); print('listo')
