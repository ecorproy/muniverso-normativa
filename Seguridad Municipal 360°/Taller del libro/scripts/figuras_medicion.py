"""Figuras de la fase 9 (andragogía del Tomo II): 16 universo de la medición, 18 cómo leer una fila del anexo A,
19 ruta del anexo B, y síntesis de los cuadrantes III y IV. Identidad visual de svglib."""
import sys, subprocess
sys.path.insert(0, '/home/claude/figuras'); sys.path.insert(0, '/home/claude/recursos')
from svglib import *
D = '/home/claude/medicion/fig/'
import os; os.makedirs(D, exist_ok=True)
W = 1200

def png(s, n):
    s.save(D + n + '.svg')
    subprocess.run(['rsvg-convert', '-w', '2100', D + n + '.svg', '-o', D + n + '.png'], check=True)

def flecha(s, d, col=INK, sw=3, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{da} marker-end="url(#ar)"/>')

# ---------- Figura 16. Lo que se mide y lo que corresponde ----------
s = SVG(W, 10)
s.add(f'<rect x="30" y="20" width="800" height="560" rx="30" fill="{AZt}" stroke="{AZ}" stroke-width="4"/>')
text(s, 60, 62, 'Lo que jurídicamente corresponde', 26, anchor='start', bold=True, fill=AZ)
text(s, 60, 92, 'los deberes determinables de cada municipalidad', 20, anchor='start', italic=True, fill=INK2)
s.add(f'<ellipse cx="330" cy="350" rx="230" ry="170" fill="{VEt}" stroke="{VE}" stroke-width="4"/>')
text(s, 330, 250, 'Lo que hoy se mide', 25, bold=True, fill=VE)
text(s, 330, 280, 'los servicios que la municipalidad presta, dentro del objeto del índice', 19, italic=True, fill=INK2, width=330)
def marca(x, y, n, col):
    s.add(f'<circle cx="{x}" cy="{y}" r="26" fill="{col}"/>'); text(s, x, y + 9, str(n), 26, bold=True, fill='white')
marca(250, 380, 1, VE); marca(410, 380, 2, AM)
marca(700, 330, 4, RO)
text(s, 700, 380, 'la omisión', 21, italic=True, fill=RO)
s.add(f'<rect x="870" y="160" width="300" height="230" rx="22" fill="{GRt}" stroke="{GR}" stroke-width="3" stroke-dasharray="9,6"/>')
text(s, 1020, 200, 'Lo que no corresponde', 22, bold=True, fill=GR, width=270)
marca(1020, 290, 3, GR)
y = 620
filas = [(1, VE, 'Hacer correctamente lo que corresponde: cumplimiento', 'El índice lo capta en los servicios que evalúa.'),
         (2, AM, 'Hacer incorrectamente lo que corresponde: cumplimiento defectuoso', 'El índice lo capta en parte: ejecución y evaluación.'),
         (3, GR, 'Hacer lo que jurídicamente no corresponde: posible actuación contraria al ordenamiento', 'No es objeto del índice.'),
         (4, RO, 'No hacer lo que jurídicamente corresponde: posible omisión antijurídica', 'El índice no puede verlo: el servicio que no se presta no entra en la nota.')]
for n, col, t, b in filas:
    marca(60, y + 26, n, col)
    ht = text(s, 105, y + 22, t, 22, anchor='start', bold=True, fill=col if col != GR else INK, width=1050)
    text(s, 105, y + 22 + ht + 2, b, 20, anchor='start', fill=INK2, width=1050)
    y += 52 + ht
y += 16
hb = need_h('La prueba del cien por ciento', 'Una nota perfecta expresa el máximo cumplimiento de los criterios del instrumento, dentro del óvalo. No dice nada de lo que queda fuera de él. La calificación jurídica definitiva depende de las circunstancias, las competencias y la exigibilidad del deber.', 1140, 23, 20, pad=28)
box(s, 30, y, 1140, hb, 'La prueba del cien por ciento', 'Una nota perfecta expresa el máximo cumplimiento de los criterios del instrumento, dentro del óvalo. No dice nada de lo que queda fuera de él. La calificación jurídica definitiva depende de las circunstancias, las competencias y la exigibilidad del deber.', fill=AMt, stroke=AM, tcol=AM, tfs=23, bfs=20, dash='10,7')
s.h = y + hb + 20; png(s, 'med_universo')

# ---------- Figura 18. Cómo leer una fila de la matriz del anexo A ----------
s = SVG(W, 10)
cols = [('Tema', '29. Residuos y limpieza', 'El tema y su deber jurídico, desarrollados en el tema mismo.', AZ, AZt),
        ('Lo que miden los instrumentos examinados', 'El aprovechamiento de lo recolectado, la tasa y la cobertura por distrito.', 'Sobre todo el IGSM 2025 de la Contraloría, sus fichas y su tabla de datos.', VE, VEt),
        ('Lo que esos instrumentos no registran', 'La continuidad del servicio y la respuesta a la denuncia.', 'Es una brecha de medición. No prueba que la prestación falte ni que el deber se incumpla.', RO, ROt),
        ('Indicadores propuestos (código y clase)', '29.1 Días sin recolección por sector (continuidad). 29.2 Cobertura por distrito (cobertura). 29.3 Plazo de atención de denuncias (oportunidad).', 'Cada código tiene su ficha en la matriz de operacionalización que acompaña la obra.', TE, TEt)]
cw = [200, 290, 290, 360]; x0 = 30; xs = [x0]
for w in cw: xs.append(xs[-1] + w)
y = 30
hh = max(need_h(None, c[0], cw[i] - 20, 20, 20, pad=26) for i, c in enumerate(cols))
for i, c in enumerate(cols):
    box(s, xs[i], y, cw[i], hh, None, c[0], fill=c[3], stroke=c[3], bcol='white', bfs=20, r=0, sw=2)
y += hh
hr = max(need_h(None, c[1], cw[i] - 20, 19, 19, pad=26) for i, c in enumerate(cols))
for i, c in enumerate(cols):
    box(s, xs[i], y, cw[i], hr, None, c[1], fill='white', stroke=c[3], bcol=INK, bfs=19, r=0, sw=2)
y += hr + 30
ha = max(need_h(None, c[2], cw[i] - 24, 19, 19, pad=30) for i, c in enumerate(cols))
for i, c in enumerate(cols):
    cx = xs[i] + cw[i] / 2
    flecha(s, f'M {cx} {y-4} L {cx} {y-26}', col=c[3])
    box(s, xs[i] + 6, y, cw[i] - 12, ha, None, c[2], fill=c[4], stroke=c[3], bcol=INK2, bfs=19, sw=2, dash='8,6')
y += ha + 30
reglas = 'Tres reglas para leerla: los indicadores miden lo que recibe la persona o el tiempo que espera; ninguna cifra de sanciones es una meta; y ningún indicador se lee solo, porque cada fila combina indicadores que se controlan entre sí.'
hb = need_h(None, reglas, 1140, 20, 20, pad=30)
box(s, 30, y, 1140, hb, None, reglas, fill=AMt, stroke=AM, bcol=INK, bfs=20)
s.h = y + hb + 20; png(s, 'anexoA_fila')

# ---------- Figura 19. La ruta del anexo B ----------
s = SVG(W, 10)
pasos = [('1. Diagnóstico general', 'Las necesidades de la población, por los medios de participación que ya existen, y las seis preguntas de la conclusión, que son señales y no incumplimientos.', False),
         ('2. Revisión tema por tema', 'Con «Revise en su municipalidad»: deberes cumplidos, incumplidos y no verificados, incluidos los que no tienen servicio, proceso ni registro. En cada uno: ¿es titular?, ¿quién ejerce?, ¿llega a la persona?', False),
         ('3. Indicadores y planificación', 'Indicadores del anexo A según el riesgo y la exigibilidad. Entran al plan de desarrollo y al plan anual operativo (CM, art. 13, inc. l) y al presupuesto (CM, art. 17, inc. i), y siguen el ciclo legal del trabajo (Ley 2166, art. 47; Ley 10159, arts. 27-29). La meta es del proceso.', True),
         ('4. Decisión y seguimiento', 'El Concejo fija la política y las prioridades (CM, art. 13); la alcaldía vigila su cumplimiento y rinde cuentas en el informe anual de labores (CM, art. 17, incs. a y g).', True)]
x = 30; w = 700; y = 30; ys = []
for t, b, ley in pasos:
    h = need_h(t, b, w - 30, 23, 19, pad=30)
    col, ct = (AZ, AZt) if ley else (VE, VEt)
    box(s, x, y, w, h, t, b, fill=ct, stroke=col, tcol=col, tfs=23, bfs=19, dash=None if ley else '9,6', center=False)
    ys.append((y, h)); y += h
    if len(ys) < 4:
        flecha(s, f'M {x+w/2} {y+2} L {x+w/2} {y+30}'); y += 34
yl = ys[-1][0] + ys[-1][1] / 2; yt = ys[0][0] + ys[0][1] / 2
flecha(s, f'M {x+w} {yl} L {x+w+40} {yl} L {x+w+40} {yt} L {x+w+4} {yt}', col=GR, dash='8,6')
text(s, x + w + 52, (yl + yt) / 2, 'cada año', 19, anchor='start', italic=True, fill=GR)
vx = 900; vw = 270
val = [('Línea de base', 'antes de aplicar'), ('Indicadores', 'seleccionados con razones'), ('Un ciclo presupuestario', 'con los factores externos'),
       ('Segunda medición', 'por otra persona'), ('Lo no detectado', 'y cómo apareció'), ('Criterios previos', 'confirma, revisa o refuta'), ('Documentar', 'para que otra municipalidad repita')]
vy = 30
text(s, vx + vw / 2, vy + 24, 'Validación', 24, bold=True, fill=AM); vy += 44
for t, b in val:
    h = need_h(t, b, vw - 20, 20, 19, pad=18)
    box(s, vx, vy, vw, h, t, b, fill=AMt, stroke=AM, tcol=AM, tfs=20, bfs=19, sw=2)
    vy += h + 8
y = max(y, vy) + 26
box(s, 30, y, 40, 26, None, None, fill=AZt, stroke=AZ, r=4, sw=2); text(s, 80, y + 20, 'obligación jurídica', 19, anchor='start', fill=INK2)
box(s, 330, y, 40, 26, None, None, fill=VEt, stroke=VE, r=4, sw=2, dash='6,4'); text(s, 380, y + 20, 'herramienta que propone el libro', 19, anchor='start', fill=INK2)
text(s, 1170, y + 20, 'Sin órganos ni plataformas nuevos', 19, anchor='end', italic=True, fill=INK2)
s.h = y + 50; png(s, 'anexoB_ruta')

# ---------- Síntesis de los cuadrantes III y IV ----------
import math
def sintesis(n, titulo, centro, items, col, colt):
    s = SVG(1200, 10)
    text(s, 40, 56, 'Lo esencial del cuadrante', 22, anchor='start', italic=True, fill=col)
    text(s, 40, 100, titulo, 32, anchor='start', bold=True, width=1120)
    k = len(items); cx = 600; Rx = 410; Ry = 330; cy = 150 + Ry + 90
    s.add(f'<circle cx="{cx}" cy="{cy}" r="118" fill="{colt}" stroke="{col}" stroke-width="5"/>')
    text(s, cx, cy - 22, centro[0], 26, bold=True, fill=col, width=200); text(s, cx, cy + 56, centro[1], 19, italic=True, fill=INK2, width=200)
    for i, (t, b) in enumerate(items):
        a = math.radians(-90 + i * 360 / k); x = cx + Rx * math.cos(a); y = cy + Ry * math.sin(a)
        s.add(f'<line x1="{cx+118*math.cos(a):.0f}" y1="{cy+118*math.sin(a):.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="{col}" stroke-width="3"/>')
        w = 320; h = need_h(t, b, w, 22, 19, pad=24)
        box(s, x - w / 2, y - h / 2, w, h, t, b, fill='white', stroke=col, tcol=col, tfs=22, bfs=19)
    s.h = cy + Ry + 110; png(s, n)
c3, c3t, _ = Q[3]; c4, c4t, _ = Q[4]
sintesis('sint_cuadrante3', 'Protección especial: quien más necesita', ('Protección especial', 'temas 19 a 27'), [
    ('Familia', 'Acreedor que modera su cobro, ayuda ante la desgracia y vía de acceso a los programas del Estado.'),
    ('Niñez y primera infancia', 'Colabora con el Patronato: territorio, transferencias, centros de cuido y personal capacitado para detectar.'),
    ('Juventud', 'Además de proteger, comparte decisiones: comité, recursos y consulta.'),
    ('Personas mayores y con discapacidad', 'Atención al público, hacienda, obra y permiso pensados para ellas.'),
    ('Cuido y violencia doméstica', 'Ve a quien cuida y a quien es cuidado; su oficina sabe qué hacer cuando llega la mujer agredida.'),
    ('Convivencia', 'Potestades sobre lo que autoriza, posee y zonifica; no prohibiciones generales.')], c3, c3t)
sintesis('sint_cuadrante4', 'Bienestar y entorno: el cantón donde se vive', ('Bienestar y entorno', 'temas 28 a 36'), [
    ('Agua y residuos', 'El cumplimiento se mide por la solución material y por la continuidad del servicio.'),
    ('Ambiente', 'Vigila de oficio lo que ocurre en su territorio, aunque el permiso sea de otro.'),
    ('Animales', 'Responde por el animal que recoge y por lo que sabe quien lo busca.'),
    ('Vivienda y espacio público', 'Ordena el territorio; recibe a tiempo y mantiene la acera.'),
    ('Cultura y deporte', 'Pide el estudio antes de demoler lo que tiene indicios de valor; responde por sus canchas.'),
    ('Economía local', 'Hace que la riqueza se produzca con los instrumentos que ya tiene, sin rebajar tributos.')], c4, c4t)
print('listo')
c1, c1t, _ = Q[1]; c2, c2t, _ = Q[2]
sintesis('sint_cuadrante1', 'Vida: las condiciones para vivir en el cantón', ('Vida', 'temas 1 a 9'), [
    ('Salud física y mental', 'Presta los servicios de salud ambiental, gasta lo que la ley manda y coordina con la autoridad sanitaria sin esconderse detrás de ella.'),
    ('Alimentación', 'Abre el lugar donde el productor encuentra al consumidor y gobierna su propio mercado con reglas claras.'),
    ('Integridad y seguridad vial', 'Una policía que actúa dentro de los límites que protegen a las personas; calles propias señaladas conforme a la técnica.'),
    ('Emergencias', 'Trata el riesgo como asunto de todos los días: no deja construir donde el río vuelve y presupuesta con anticipación.'),
    ('Adicciones', 'No cura, pero decide cuántos lugares de venta hay y dónde, y vigila lo que ocurre alrededor del mostrador.'),
    ('Calle y final de la vida', 'La persona en la calle es sujeto de un servicio; el cementerio debe alcanzar a todos los habitantes.')], c1, c1t)
sintesis('sint_cuadrante2', 'Dignidad: el trato que merece cada persona', ('Dignidad', 'temas 10 a 18'), [
    ('Igualdad y género', 'Reparte sus servicios sin excluir a nadie y cumple el ciclo de la política de igualdad.'),
    ('Personas migrantes', 'La nacionalidad no decide a quién servir, salvo que lo disponga la Constitución o la ley.'),
    ('Trato y trámites', 'El reglamento organiza la recepción, pero no convierte una regla de oficina en la pérdida de un derecho.'),
    ('Información, participación y datos', 'La información pertenece a los vecinos, la participación tiene efectos y negar a alguien sus propios datos debe justificarse.'),
    ('Acceso digital', 'Abre canales propios con plazos, sin cerrar la vía presencial a quien no tiene conexión.'),
    ('Trabajo y sustento', 'Resuelve la licencia en plazo y solo la niega por las causas que fija el Código.')], c2, c2t)
