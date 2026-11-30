"""Quita la entrada duplicada «[Fichas de indicadores…]» cuando la misma lista de referencias ya tiene la forma sin corchetes."""
import sys
from docx import Document
fi, fo = sys.argv[1:3]; d = Document(fi); P = d.paragraphs
B = 'Contraloría General de la República. (2025). [Fichas de indicadores del Índice de Gestión de Servicios Municipales 2025].'
L = 'Contraloría General de la República. (2025). Fichas de indicadores del Índice de Gestión de Servicios Municipales 2025.'
n = 0
for i, p in enumerate(P):
    if p.text.strip() == B and any(P[j].text.strip() == L for j in (i - 1, i + 1) if 0 <= j < len(P)):
        p._p.getparent().remove(p._p); n += 1
d.save(fo); print('quitadas', n)
