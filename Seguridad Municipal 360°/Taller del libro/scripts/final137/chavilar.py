import sys
from docx import Document
REP=[('al que llamaremos Valle Alto.','al que llamaremos Chavilar.'),
 ('Valle Alto tiene cinco distritos, uno urbano y cuatro rurales, una municipalidad con un presupuesto modesto y un Concejo que acaba de iniciar su periodo.',
  'Chavilar tiene cinco distritos, uno urbano y cuatro rurales. La Municipalidad de Chavilar tiene un presupuesto modesto y un Concejo que acaba de iniciar su periodo.'),
 ('Valle Alto descubre que confundía','La Municipalidad de Chavilar descubre que confundía'),
 ('Valle Alto no intenta medir','La Municipalidad de Chavilar no intenta medir'),
 ('Valle Alto no cumple todavía','La Municipalidad de Chavilar no cumple todavía')]
f=sys.argv[1]; d=Document(f); n=0
for p in d.paragraphs:
    for o,nw in REP:
        for r in p.runs:
            if o in r.text: r.text=r.text.replace(o,nw); n+=1
d.save(f)
m='/home/claude/libro/anexos/src/anexos.md'; s=open(m).read(); k=0
for o,nw in REP:
    if o in s: s=s.replace(o,nw); k+=1
open(m,'w').write(s)
print('word',n,'md',k, 'quedan word', sum('Valle Alto' in p.text for p in Document(f).paragraphs), 'md', s.count('Valle Alto'))
