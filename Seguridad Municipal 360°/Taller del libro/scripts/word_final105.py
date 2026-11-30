"""Word final104 -> final105: dos párrafos en el capítulo 3 sobre las dos lecturas que desvían la tesis (ir más allá de la ley; un índice comparativo nuevo)."""
import sys, copy
from docx import Document
fi, fo = sys.argv[1:3]; d = Document(fi)
md = open('/home/claude/libro/cap03/chk_X/cap03.md').read().split('\n')
nuevos = [l for l in md if l.startswith('Cuando esta idea se discute en público') or l.startswith('La segunda lectura acepta el problema')]
assert len(nuevos) == 2 and '*' not in ''.join(nuevos) and '[' not in ''.join(nuevos)
base = [p for p in d.paragraphs if p.text.startswith('Determinar omisiones tiene un riesgo que Leiva')]
assert len(base) == 1; ancla = base[0]._p
for t in nuevos:
    p = copy.deepcopy(ancla)
    for r in list(p.findall('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r'))[1:]: p.remove(r)
    for h in list(p.findall('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}hyperlink')): p.remove(h)
    r = p.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r')
    ts = r.findall('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')
    for x in ts[1:]: r.remove(x)
    ts[0].text = t; ts[0].set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    ancla.addnext(p); ancla = p
d.save(fo); print('listo')

# referencia del voto 2021-024259 en la lista del capítulo 3, copiada de otra lista con su enlace
d = Document(fo)
body = d.element.body; P = d.paragraphs
txt = lambda p: p.text
h3 = [i for i, p in enumerate(P) if p.style.name.startswith('Heading 1') and p.text.strip() == '3. El concepto'][0]
h4 = [i for i, p in enumerate(P) if p.style.name.startswith('Heading 1') and p.text.strip() == '4. La persona en el centro'][0]
modelo = [p for p in P[h4:] if p.text.startswith('Sala Constitucional de la Corte Suprema de Justicia. (2021, 29 de octubre). Voto N.° 2021-024259')][0]
siguiente = [p for p in P[h3:h4] if p.text.startswith(sys.argv[3])]
assert len(siguiente) == 1, len(siguiente)
siguiente[0]._p.addprevious(copy.deepcopy(modelo._p))
d.save(fo); print('referencia agregada')
