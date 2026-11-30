"""final116 -> final117: C-204-2025 en el capítulo 2 (contralor no jerárquico) y C-201-2025 ampliado en el tema 25 (conceptos de los permisos de cuido)."""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
XS = '{http://www.w3.org/XML/1998/namespace}space'
fi, fo = sys.argv[1:3]; d = Document(fi)
def md(u, f): return open(f'/home/claude/libro/{u}/chk_X/{f}').read()
def run_plano(p, texto):
    nr = copy.deepcopy(p.runs[-1]._r)
    for x in nr.findall(qn('w:rPr')): nr.remove(x)
    for x in nr.findall(qn('w:t'))[1:]: nr.remove(x)
    t = nr.find(qn('w:t')); t.text = texto; t.set(XS, 'preserve'); return nr
def segmento(texto, desde, hasta):
    i = texto.index(desde); j = texto.index(hasta, i) + len(hasta); f = texto[i:j]; assert '*' not in f and '[[' not in f; return f
def tras_frase(fin, nuevo):
    ps = [p for p in d.paragraphs if fin in p.text]; assert len(ps) == 1, (fin, len(ps)); p = ps[0]
    objetivo = p.text.index(fin) + len(fin); acc = 0
    for r in p.runs:
        if acc + len(r.text) >= objetivo:
            corte = objetivo - acc; resto = r.text[corte:]; r.text = r.text[:corte]
            nr = run_plano(p, nuevo); r._r.addnext(nr)
            if resto: nr.addnext(run_plano(p, resto))
            return
        acc += len(r.text)
# capítulo 2
m2 = md('cap02', 'all.md')
tras_frase('que es el límite del artículo 181 de esa ley (TCA, Resolución N.° 5767-2026, cons. II).' if False else 'que es el límite del artículo 181 de esa ley',
           None) if False else None
fin2 = [l for l in m2.split('\n') if 'La Procuraduría ha leído ese límite' in l][0]
i = fin2.index(' La Procuraduría ha leído ese límite'); antes = fin2[:i]; nuevo2 = fin2[i:]
assert '*' not in nuevo2
tras_frase(antes[-60:], nuevo2)
# tema 25: párrafo nuevo después del que termina en la motivación
m25 = md('t25', 't25.md')
par = [l for l in m25.split('\n') if l.startswith('El dictamen dio además contenido')][0]; assert '*' not in par
prev = [l for l in m25.split('\n') if l.startswith('En 2025, la Procuraduría examinó si los dos permisos')][0]
ps = [p for p in d.paragraphs if p.text.startswith('En 2025, la Procuraduría examinó si los dos permisos')]; assert len(ps) == 1
base = ps[0]; np_ = copy.deepcopy(base._p)
for ch in list(np_):
    if ch.tag != qn('w:pPr'): np_.remove(ch)
np_.append(run_plano(base, par)); base._p.addnext(np_)
d.save(fo); print('listo')
