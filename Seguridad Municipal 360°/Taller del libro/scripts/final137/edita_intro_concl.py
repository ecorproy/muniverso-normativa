"""Aplica los cambios de coherencia a introducción y conclusión (Word y fuentes md)."""
import copy, re, sys
from docx import Document
from docx.oxml.ns import qn

FI, FO = sys.argv[1:3]
d = Document(FI)
P = d.paragraphs
L = '/home/claude/libro/'
fallos = []

# ---------------- reemplazos dentro de un párrafo ----------------
REP = [
    # introducción
    ('Tiene seis estaciones,', 'Tiene ocho estaciones,'),
    ('lo exigible es prever (capítulo 4 y conclusión).', 'lo exigible es prever (capítulos 4 y 5, y conclusión).'),
    ('reúne las treinta y seis brechas (capítulo 3, temas y anexos A y B).',
     'reúne las treinta y seis brechas (capítulos 3 y 6, temas y anexos A y B).'),
    ('cómo hace el gobierno local que el derecho exista y qué se mide hoy.',
     'cómo hace el gobierno local que el derecho exista, qué se mide hoy y, al final, cuáles son sus deberes en ese ámbito.'),
    ('La sexta estación es el regreso.', 'La octava estación es el regreso.'),
    ('El capítulo 4 le muestra cómo se exige y se mide el servicio.',
     'El capítulo 4 le muestra cómo se exige y se mide el servicio; el capítulo 5, con qué medios puede cumplir, y el anexo D le ofrece modelos de acuerdos y reglamentos.'),
    ('le sirve como guía de trabajo.',
     'le sirve como guía de trabajo. Si planifica o mide, encontrará el método en el capítulo 6 y en los anexos A a C.'),
    ('la portada de cada cuadrante, las síntesis,',
     'la portada de cada cuadrante, las síntesis, los esquemas para entender una idea,'),
    # conclusión
    ('y reunió en los anexos la matriz de lo exigible y el método para aplicarla.',
     'reunió en el capítulo 5 los medios con que se cumple, contrastó en el capítulo 6 la medición con el deber y dejó en los anexos la matriz de lo exigible, el método para aplicarla, un cantón de ejemplo, modelos de acuerdos y reglamentos y la cronología normativa.'),
    ('es la omisión que después reprocha la Sala.',
     'es la omisión que después reprocha la Sala. El capítulo 5 ordenó esas respuestas: el medio puede variar; el titular del deber, no.'),
    ('la figura 16 resume esa diferencia.',
     'la figura 16 resume esa diferencia, y el capítulo 6 la clasificó en cinco brechas: el deber sin medida, la existencia en lugar del funcionamiento, el producto en lugar del resultado, la oferta en lugar de la distribución y el plazo de quien invierte.'),
    ('Es la red de Vermissa, donde los tributos extorsionan, la obra pública se abandona y la policía protege al que manda.',
     'Es la red de Vermissa, donde hay concejales electos, se cobran tributos y hay policía, pero todo sirve al que manda: la forma queda intacta y el fondo cambia de dueño.'),
    ('en los términos que el propio anexo fija.',
     'en los términos que el propio anexo fija. El anexo C lo recorre en un cantón imaginario, con datos ficticios, para mostrar cómo se encadenan las decisiones, no para probar su eficacia.'),
    ('El micelio, la célula y el método de Holmes sirvieron para explicar;',
     'El micelio, la célula, el método de Holmes y la Vermissa de Conan Doyle sirvieron para explicar;'),
    ('indicadores que el cantón pueda llevar año tras año,',
     'indicadores que el cantón pueda llevar año tras año, con el método del anexo B y el contraste del capítulo 6,'),
    ('puede apoyarse en las competencias que ya existen, leídas juntas.',
     'puede apoyarse en las competencias que ya existen, leídas juntas; el anexo D ofrece modelos de acuerdo y de reglamento para empezar.'),
]

def reemplaza_en_parrafo(p, old, new):
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new, 1)
            return True
    if old in p.text:  # repartido en varias corridas: une las corridas con el formato de la primera afectada
        runs = p.runs
        txt = ''.join(r.text for r in runs)
        i = txt.find(old); j = i + len(old); pos = 0; first = None
        for r in runs:
            a, b = pos, pos + len(r.text); pos = b
            if b <= i or a >= j:
                continue
            if first is None:
                first = r
                r.text = r.text[:i - a] + new + (r.text[j - a:] if b > j else '')
            else:
                r.text = r.text[j - a:] if b > j else ''
        return True
    return False

for old, new in REP:
    hits = [p for p in d.paragraphs if old in p.text]
    if len(hits) != 1:
        fallos.append(('word', old[:60], len(hits))); continue
    reemplaza_en_parrafo(hits[0], old, new)

# ---------------- párrafos nuevos ----------------
def nuevo_despues(ref, texto):
    """Copia el párrafo ref (estilo y formato de la primera corrida) y lo coloca después de él."""
    e = copy.deepcopy(ref._p)
    runs = e.findall(qn('w:r'))
    for r in runs[1:]:
        e.remove(r)
    for hl in e.findall(qn('w:hyperlink')):
        e.remove(hl)
    r0 = runs[0]
    for t in r0.findall(qn('w:t'))[1:]:
        r0.remove(t)
    rpr = r0.find(qn('w:rPr'))
    if rpr is not None:
        for tag in ('w:i', 'w:iCs', 'w:b', 'w:bCs'):
            x = rpr.find(qn(tag))
            if x is not None: rpr.remove(x)
    # segmentos en cursiva marcados con *...*
    partes = re.split(r'(\*[^*]+\*)', texto)
    base = copy.deepcopy(r0); e.remove(r0)
    for parte in partes:
        if not parte: continue
        r = copy.deepcopy(base)
        t = r.find(qn('w:t'))
        cursiva = parte.startswith('*')
        t.text = parte.strip('*') if cursiva else parte
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        if cursiva:
            rp = r.find(qn('w:rPr'))
            if rp is None:
                rp = r.makeelement(qn('w:rPr'), {}); r.insert(0, rp)
            rp.append(rp.makeelement(qn('w:i'), {}))
        e.append(r)
    ref._p.addnext(e)
    return e

def unico(pref):
    h = [p for p in d.paragraphs if p.text.startswith(pref)]
    assert len(h) == 1, (pref, len(h))
    return h[0]

SEXTA = 'La sexta estación son los medios. El capítulo 5 reúne lo que los temas responden cuando preguntan con qué se paga y cómo se hace existir el servicio: el presupuesto, las tasas, las transferencias con destino, los convenios, los préstamos, las empresas municipales y la sociedad pública de economía mixta. Su regla es que los medios cambian la forma de cumplir y dejan intacta la titularidad de la obligación.'
SEPTIMA = 'La séptima estación es la medición. El capítulo 6 pone el deber al lado del indicador, lee la matriz del anexo A y nombra cinco brechas entre lo que la ley exige y lo que hoy se mide.'
CIERRE = 'Cada cuadrante termina con un cierre que reúne lo que comparten sus nueve temas. Los anexos son la caja de herramientas: la matriz de lo exigible, el método para aplicarla, un cantón imaginario donde se aplica, modelos de acuerdos y reglamentos y la cronología normativa. La obra se publica en dos tomos: el primero llega hasta el tema 18; el segundo empieza en el Cuadrante III y contiene los capítulos 5 y 6, la conclusión y los anexos.'
IMAGENES = 'Tres imágenes acompañan el viaje: el micelio, que muestra la red; la célula, que pone a dos personas en el centro, y la Vermissa de *El valle del terror* (Conan Doyle, s. f.), que muestra lo contrario, un municipio cuyas instituciones siguen en pie y sirven a uno solo.'

quinta = unico('La quinta estación es el territorio')
e6 = nuevo_despues(quinta, SEXTA)
from docx.text.paragraph import Paragraph
e7 = nuevo_despues(Paragraph(e6, quinta._parent), SEPTIMA)
octava = unico('La octava estación es el regreso.')
nuevo_despues(octava, CIERRE)
hay2 = unico('Hay dos clases de imágenes.')
nuevo_despues(hay2, IMAGENES)

# referencia de la novela en las referencias de la introducción
ref_cd = next(p for p in d.paragraphs if p.style.name == 'Referencia' and p.text.startswith('Conan Doyle, A. (s. f.). El valle del terror'))
cg = next(p for p in d.paragraphs if p.style.name == 'Referencia' and p.text.startswith('Cortés García, E. (2026). Derecho municipal'))
cg._p.addprevious(copy.deepcopy(ref_cd._p))  # «Conan» precede a «Cortés»

# ---------------- «Anexo X» en minúscula dentro del texto corrido ----------------
pat = re.compile(r'(?<=[a-záéíóúñ,] )Anexo ([A-E])\b')
n_anx = 0
for p in d.paragraphs:
    if p.style.name.startswith(('Heading', 'Referencia', 'TOC')) or 'TOC' in p.style.name:
        continue
    for r in p.runs:
        if pat.search(r.text):
            r.text, k = pat.subn(r'anexo \1', r.text); n_anx += k
d.save(FO)

# ---------------- fuentes md ----------------
md_fallos = []
for f in (L + 'intro/src/intro.md', L + 'conclusion/src/conclusion.md'):
    s = open(f, encoding='utf-8').read()
    for old, new in REP:
        if old in s: s = s.replace(old, new, 1)
    if 'intro.md' in f:
        s = s.replace(next(l for l in s.split('\n') if l.startswith('La quinta estación es el territorio')),
                      next(l for l in s.split('\n') if l.startswith('La quinta estación es el territorio')) + '\n\n' + SEXTA + '\n\n' + SEPTIMA, 1)
        lo = next((l for l in s.split('\n') if l.startswith('La octava estación es el regreso.')), None)
        if lo: s = s.replace(lo, lo + '\n\n' + CIERRE, 1)
        lh = next((l for l in s.split('\n') if l.startswith('Hay dos clases de imágenes.')), None)
        if lh: s = s.replace(lh, lh + '\n\n' + IMAGENES, 1)
    open(f, 'w', encoding='utf-8').write(s)
    for old, new in REP:
        if old in open(f, encoding='utf-8').read() or (new not in s and old not in s):
            md_fallos.append((f.split('/')[-1], old[:50]))
import glob
n_md = 0
for f in glob.glob(L + '*/src/*.md'):
    s = open(f, encoding='utf-8').read(); out = []
    for l in s.split('\n'):
        if not l.startswith('#'):
            l, k = pat.subn(r'anexo \1', l); n_md += k
        out.append(l)
    open(f, 'w', encoding='utf-8').write('\n'.join(out))
print('fallos word', fallos)
print('md sin aplicar', md_fallos)
print('anexo en minúscula: word', n_anx, 'md', n_md)
