"""Sustituye en el Word el texto de párrafos sin formato interno por el que compuso el constructor.
Uso: reemplaza_parrafos.py entrada.docx salida.docx ruta.md "inicio del párrafo" ["otro inicio" ...]"""
import sys
from docx import Document
fi, fo, mdp, *inis = sys.argv[1:]; d = Document(fi); md = open(mdp).read().split('\n')
for ini in inis:
    nuevo = [l for l in md if l.startswith(ini)]; assert len(nuevo) == 1, ini; nuevo = nuevo[0]; assert '*' not in nuevo
    ps = [p for p in d.paragraphs if p.text.startswith(ini)]; assert len(ps) == 1, (ini, len(ps)); p = ps[0]
    assert not any(r.italic or r.bold for r in p.runs), ('el párrafo tiene formato interno', ini)
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
    p.runs[0].text = nuevo; print('ok:', ini[:50])
d.save(fo)
