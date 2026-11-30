"""final115 -> final116: C-220-2025 en el tema 33 (responsabilidad administrativa por el visado; nulidad; Concejo) y referencias faltantes."""
import sys, copy, re
from docx import Document
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi)
md = open('/home/claude/libro/t33/chk_X/t33.md').read()
def frase(desde, hasta):
    i = md.index(desde); j = md.index(hasta, i) + len(hasta); f = md[i:j]; assert '*' not in f and '[[' not in f; return f
fin = 'a quien confió en él (C-220-2025, concl. 3).'
ps = [p for p in d.paragraphs if fin in p.text]; assert len(ps) == 1, len(ps)
p = ps[0]; nuevo = frase(' La razón es el principio', 'Concejo Municipal (C-220-2025, ap. II).')
# insertar justo después de 'fin' dentro del párrafo: localizar el run que contiene el final
acc = ''; objetivo = p.text.index(fin) + len(fin)
for r in p.runs:
    acc += r.text
    if len(acc) >= objetivo:
        corte = len(r.text) - (len(acc) - objetivo)
        nr = copy.deepcopy(r._r)
        for x in nr.findall(qn('w:rPr')): nr.remove(x)
        for x in nr.findall(qn('w:t'))[1:]: nr.remove(x)
        resto = r.text[corte:]; r.text = r.text[:corte]
        nr.find(qn('w:t')).text = nuevo + ''; nr.find(qn('w:t')).set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        r._r.addnext(nr)
        if resto:
            rr = copy.deepcopy(r._r); 
            for x in rr.findall(qn('w:t'))[1:]: rr.remove(x)
            rr.find(qn('w:t')).text = resto; rr.find(qn('w:t')).set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); nr.addnext(rr)
        break
assert nuevo.strip() in p.text
refs = [l for l in open('/home/claude/libro/t33/chk_X/zz_referencias.md').read().split('\n') if l.strip() and not l.startswith('#')]
P = d.paragraphs
a = [n for n, q in enumerate(P) if q.style.name == 'Heading 2' and q.text.strip() == '33. Espacio público y movilidad'][0]
b = next(n for n in range(a + 1, len(P)) if P[n].style.name == 'Heading 1' or (P[n].style.name == 'Heading 2' and re.match(r'^\d+\. ', P[n].text.strip())))
hr = [n for n in range(a, b) if P[n].text.strip() == 'Referencias'][-1]
lista = [q for q in P[hr + 1:b] if q.text.strip()]
tiene = {re.sub(r'\s+', ' ', q.text.strip()) for q in lista}
for k, ref in enumerate(refs):
    plano = re.sub(r'\s+', ' ', ref.replace('*', '').strip())
    if plano in tiene: continue
    np_ = copy.deepcopy(lista[0]._p)
    for ch in list(np_):
        if ch.tag != qn('w:pPr'): np_.remove(ch)
    for k2, seg in enumerate(ref.split('*')):
        if not seg: continue
        rr = np_.makeelement(qn('w:r'), {})
        if k2 % 2:
            rp = rr.makeelement(qn('w:rPr'), {}); rp.append(rp.makeelement(qn('w:i'), {})); rr.append(rp)
        t = rr.makeelement(qn('w:t'), {}); t.text = seg; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); rr.append(t); np_.append(rr)
    sig = next((re.sub(r'\s+', ' ', r.replace('*', '').strip()) for r in refs[k + 1:] if re.sub(r'\s+', ' ', r.replace('*', '').strip()) in tiene), None)
    dest = [q for q in lista if re.sub(r'\s+', ' ', q.text.strip()) == sig] if sig else []
    (dest[0]._p.addprevious(np_) if dest else lista[-1]._p.addnext(np_)); print('ref nueva:', plano[:90])
d.save(fo); print('listo')
# segunda pasada: la primera mención de la Constitución pasó a este nuevo pasaje
d = Document(fo)
for p in d.paragraphs:
    if p.text.startswith('La Procuraduría tiene la acera por bien demanial'):
        largo = 'Constitución Política de la República de Costa Rica [CP], 1949, art'
        for r in p.runs:
            if largo in r.text: r.text = r.text.replace(largo, 'CP, art'); break
        else: raise SystemExit('no encontré la mención larga en un solo run')
d.save(fo); print('CP abreviada')
