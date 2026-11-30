"""final106 -> final107: las secciones de los capítulos dejan de empezar en página nueva (los temas, los capítulos y los cuadrantes sí la conservan)."""
import sys, re
from docx import Document
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi); n = 0
for p in d.paragraphs:
    pb = p._p.find('.//' + qn('w:pageBreakBefore'))
    if pb is None: continue
    if p.style.name == 'Heading 2' and re.match(r'^\d+\. ', p.text.strip()): continue
    if p.style.name == 'Heading 1': continue
    pb.getparent().remove(pb); n += 1
d.save(fo); print('saltos quitados', n)
