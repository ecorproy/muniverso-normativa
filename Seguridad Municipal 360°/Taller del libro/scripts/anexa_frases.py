"""Añade al Word, al final de un fragmento ya existente, el texto nuevo tal como lo compuso el constructor (chk_X).
Uso: anexa_frases.py entrada.docx salida.docx ruta.md "inicio del texto nuevo" ["otro inicio" ...]
Para cada inicio busca en el .md el párrafo que lo contiene, toma lo que va desde el inicio hasta el fin de la frase anterior
a la siguiente parte ya presente en el Word (o hasta el fin del párrafo) y lo inserta tras el texto que lo precede."""
import sys, copy
from docx import Document
from docx.oxml.ns import qn
XS = '{http://www.w3.org/XML/1998/namespace}space'
fi, fo, mdp, *inicios = sys.argv[1:]; d = Document(fi); md = open(mdp).read().replace('*', '')
def plano(p, texto):
    nr = copy.deepcopy(p.runs[-1]._r)
    for x in nr.findall(qn('w:rPr')): nr.remove(x)
    for x in nr.findall(qn('w:t'))[1:]: nr.remove(x)
    t = nr.find(qn('w:t')); t.text = texto; t.set(XS, 'preserve'); return nr
for ini in inicios:
    par = [l for l in md.split('\n') if ini in l]; assert len(par) == 1, (ini, len(par)); par = par[0]
    i = par.index(ini); antes = par[:i]; resto = par[i:]
    ps = [p for p in d.paragraphs if p.text.strip() and antes[-70:] in p.text]; assert len(ps) == 1, (ini, len(ps)); p = ps[0]
    despues_word = p.text[p.text.index(antes[-70:]) + 70:]
    nuevo = resto[:len(resto) - len(despues_word)] if despues_word and resto.endswith(despues_word) else resto
    assert not despues_word or resto.endswith(despues_word), ('el resto del párrafo no coincide', ini)
    objetivo = p.text.index(antes[-70:]) + 70; acc = 0
    for r in p.runs:
        if acc + len(r.text) >= objetivo:
            corte = objetivo - acc; cola = r.text[corte:]; r.text = r.text[:corte]
            nr = plano(p, nuevo); r._r.addnext(nr)
            if cola: nr.addnext(plano(p, cola))
            break
        acc += len(r.text)
    assert nuevo in p.text, ('tras insertar no aparece', ini)
    print('ok:', ini[:50])
d.save(fo)
