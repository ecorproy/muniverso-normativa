"""Word final101 -> final102: precisiones del autor sobre el alcance del índice (validez, nota perfecta), las cuatro situaciones con su calificación y la figura 16 actualizada."""
import sys, hashlib
from docx import Document
from docx.oxml.ns import qn
from PIL import Image
fi, fo = sys.argv[1:3]; d = Document(fi)
CAMBIOS = [
 ("Los instrumentos vigentes evalúan con validez la gestión de los servicios que cada municipalidad presta;", "Los instrumentos vigentes evalúan la gestión de los servicios que cada municipalidad presta, dentro de su objeto y su alcance;"),
 ("El índice mide con validez lo que dice medir: cómo gestiona cada municipalidad los servicios que presta.", "El índice evalúa la gestión de los servicios municipales comprendidos dentro de su objeto y alcance metodológico. Sus resultados deben interpretarse dentro de esos límites, sin extender sus conclusiones a la totalidad del mandato constitucional municipal."),
 ("Esa nota prueba que cumple los indicadores de los servicios que presta y que los planifica, ejecuta y evalúa como el índice espera.", "Esa nota expresa el máximo cumplimiento de los criterios de evaluación establecidos por el instrumento, conforme a su metodología, alcance y fuentes de información."),
 ("Frente a un deber caben cuatro situaciones: hacer bien lo que corresponde, hacerlo mal, hacer lo que no corresponde y dejar de hacer lo que corresponde. Los instrumentos de gestión captan las dos primeras dentro de su objeto.",
  "Frente a un deber caben cuatro situaciones, y conviene no confundirlas. Hacer correctamente lo que corresponde es cumplimiento. Hacer incorrectamente lo que corresponde es cumplimiento defectuoso. Hacer lo que jurídicamente no corresponde es una posible actuación contraria al ordenamiento. No hacer lo que jurídicamente corresponde es una posible omisión antijurídica. La calificación jurídica definitiva depende de las circunstancias, de las competencias y de la exigibilidad del deber. Los instrumentos de gestión captan las dos primeras situaciones dentro de su objeto."),
 ("Cada uno es válido para su objeto.", "Cada uno responde a su propio objeto."),
 ("No descubre una falla de los instrumentos oficiales, que miden con rigor lo que declaran medir.", "No descubre una falla de los instrumentos oficiales, que evalúan lo que declaran evaluar dentro de su objeto."),
]
for a, b in CAMBIOS:
    hits = [r for p in d.paragraphs for r in p.runs if a in r.text]
    assert len(hits) == 1, (a[:50], len(hits)); hits[0].text = hits[0].text.replace(a, b)
old = hashlib.md5(open('/tmp/med_universo_old.png', 'rb').read()).hexdigest(); NEW = '/home/claude/medicion/fig/med_universo.png'; n = 0
for pic in d.element.body.iter(qn('pic:pic')):
    part = d.part.related_parts[pic.find('.//' + qn('a:blip')).get(qn('r:embed'))]
    if hashlib.md5(part.blob).hexdigest() == old:
        part._blob = open(NEW, 'rb').read(); w, h = Image.open(NEW).size
        inl = pic.getparent().getparent().getparent(); ext = inl.find(qn('wp:extent')); cx = int(ext.get('cx')); cy = round(cx * h / w)
        for e in (ext, pic.find('.//' + qn('a:ext'))): e.set('cx', str(cx)); e.set('cy', str(cy))
        n += 1
assert n == 1, n
d.save(fo); print('listo')
