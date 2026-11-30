"""Repara los hipervínculos de las notas al pie que vinieron del Word del autor sin su relación (Word mostraba «¡Error! Referencia de hipervínculo no válida.»).
Los vínculos con texto reciben su relación (destino tomado del Word del autor); los que quedaron vacíos al corregir las letras de la Sala Primera se eliminan, porque su dirección ya figura como texto.
Uso: vinculos_notas.py docx_autor entrada.docx salida.docx"""
import sys, re, zipfile
A, fi, fo = sys.argv[1:4]
za = zipfile.ZipFile(A); fa = za.read('word/footnotes.xml').decode(); ra = za.read('word/_rels/footnotes.xml.rels').decode()
tgt = {}
for m in re.finditer(r'<Relationship [^>]*>', ra):
    t = m.group(0); tgt[re.search(r'Id="([^"]+)"', t).group(1)] = re.search(r'Target="([^"]+)"', t).group(1)
HL = re.compile(r'<w:hyperlink[^>]*r:id="([^"]+)"[^>]*>(.*?)</w:hyperlink>', re.S)
txt = lambda s: ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', s))
la = [(m.group(1), txt(m.group(2))) for m in HL.finditer(fa)]
zi = zipfile.ZipFile(fi); fx = zi.read('word/footnotes.xml').decode(); rx = zi.read('word/_rels/footnotes.xml.rels').decode()
i = 0; nuevos = []; rep = [0, 0]
def sub(m):
    global i
    rid_a, t_a = la[i]; i += 1; t = txt(m.group(2))
    if not t.strip():
        rep[1] += 1; return ''
    assert t == t_a, (t[:40], t_a[:40]); assert tgt[rid_a].startswith('http'), tgt[rid_a]
    nid = f'rIdNota{900 + i}'
    nuevos.append(f'<Relationship Id="{nid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="{tgt[rid_a]}" TargetMode="External"/>')
    rep[0] += 1; return m.group(0).replace(f'r:id="{m.group(1)}"', f'r:id="{nid}"', 1)
fx2 = HL.sub(sub, fx); assert i == len(la)
rx2 = rx.replace('</Relationships>', ''.join(nuevos) + '</Relationships>')
with zipfile.ZipFile(fo, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        data = zi.read(it.filename)
        if it.filename == 'word/footnotes.xml': data = fx2.encode()
        elif it.filename == 'word/_rels/footnotes.xml.rels': data = rx2.encode()
        zo.writestr(it, data)
print('con relación:', rep[0], '| vacíos eliminados:', rep[1])
