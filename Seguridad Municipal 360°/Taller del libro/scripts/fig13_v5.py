"""Figura 13 (v5, 29-11-2026), versión legible en cuatro páginas, con el mismo contenido de la v4.
A1: de la actividad a las salidas, momentos de una salida y destinatarios. A2: de lo entregado al valor público y niveles de medición.
B1: obligaciones del superior y de la jefatura. B2: obligaciones de cada persona servidora y de la administración."""
exec(open('/home/claude/adenda_scripts/fig_legibles_base.py').read())

# ============================================================ A1
FB, FT = 21, 23
s = nuevo(); y = titulo(s, 0, 'A. De la actividad municipal a los productos, servicios y resultados (1 de 2)')
TPRO = 'actividades interrelacionadas que utilizan o transforman entradas para generar salidas previstas'
TPRY = 'esfuerzo temporal organizado para alcanzar objetivos y resultados específicos, con plazo'
hp = max(need_h('Proceso', TPRO, 330, FT, FB, pad=30), need_h('Proyecto', TPRY, 330, FT, FB, pad=30))
ha = 2 * hp + 56
xa, ya, wa = 20, y + 10, 360
box(s, xa, ya, wa, ha, 'Actividades y tareas', 'lo que hacen las personas. La actividad contribuye al objetivo del proceso y puede generar una salida verificable (Bravo Carrasco, 2009, pp. 28-29)', fill=GRt, stroke=GR, tcol=INK, tfs=FT, bfs=FB, r=12, sw=2.5)
box(s, 420, ya, 330, hp, 'Proceso', TPRO, fill=AZt, stroke=AZ, tcol=AZ, tfs=FT, bfs=FB, r=12, sw=3)
box(s, 420, ya + hp + 56, 330, hp, 'Proyecto', TPRY, fill=AZt, stroke=AZ, tcol=AZ, tfs=FT, bfs=FB, r=12, sw=3)
for yy in (ya + hp / 2, ya + hp + 56 + hp / 2): flecha(s, f'M {xa + wa + 2} {yy} L 417 {yy}')
flecha(s, f'M 450 {ya + hp + 2} L 450 {ya + hp + 53}', col=VE, sw=2.5); flecha(s, f'M 720 {ya + hp + 54} L 720 {ya + hp + 3}', col=VE, sw=2.5)
text(s, 585, ya + hp + 34, 'no se excluyen', FB, italic=True, fill=VE)
box(s, 790, ya, 390, ha, 'Salidas verificables', 'intermedias (las usa una actividad posterior del proceso) o finales (cierran el proceso; su destinatario puede ser interno o externo)', fill=AZm, stroke=AZ, tcol=AZ, tfs=FT + 1, bfs=FB, r=12, sw=3)
for yy in (ya + hp / 2, ya + hp + 56 + hp / 2): flecha(s, f'M 752 {yy} L 787 {yy}')
y = ya + ha
y, _ = fila(s, y + 22, [('Bienes', 'la acera construida', 'white', AZ), ('Servicios', 'la recolección de residuos', 'white', AZ),
                        ('Información y documentos', 'un informe técnico', 'white', AZ), ('Decisiones administrativas', 'una licencia otorgada o denegada', 'white', AZ)])
y = nota(s, y + 34, 'Las cuatro clases de salida. Un proyecto puede servirse de los procesos de la institución y crear, modificar o mejorar procesos. Ambos generan salidas. '
         'El servicio no es una etapa previa al producto: bienes y servicios son clases de salida (Mallar, 2010, sección Elementos del proceso).')
y = seccion(s, y + 4, 'Los momentos de una salida')
mom = [('Se genera', None, AZt, AZ), ('Se verifica', '¿cumple los requisitos legales y técnicos?', AMt, AM),
       ('Se entrega o presta', 'al destinatario inmediato', AZt, AZ), ('Puede usarse', 'no toda salida requiere uso posterior', TEt, TE, '6,5'),
       ('Puede producir efectos', 'no siempre los previstos', TEt, TE, '6,5')]
y, cm = fila(s, y + 16, mom, flechas=True, gap=26, tfs=FT - 1)
x0_, _, w0, _ = cm[0]; x1_, _, w1, _ = cm[1]
text(s, x1_ + w1 + 4, cm[1][1] + cm[1][3] / 2 - 10, 'sí', FB, anchor='start', italic=True, fill=INK2)
flecha(s, f'M {x1_ + w1 / 2} {y + 2} L {x1_ + w1 / 2} {y + 22} L {x0_ + w0 / 2} {y + 22} L {x0_ + w0 / 2} {y + 4}', dash='6,5', sw=2.5)
y = nota(s, y + 50, 'no conforme: se corrige o se rechaza (Beltrán Sanz et al., 2002, p. 31)', FB, INK2, anchor='start', x=x1_ + w1 / 2 + 12, width=900)
y, cd = fila(s, y + 18, [('Destinatario inmediato', 'quien recibe la salida: otro proceso, otra oficina o la persona solicitante. Puede ser interno o externo.', TEt, TE),
                         ('Beneficiario final', 'la persona y la colectividad del cantón: la razón última de la gestión municipal, aunque no reciba cada salida intermedia', TEt, TE)],
             gap=80, flechas=True, col_flecha=TE)
text(s, W / 2, cd[0][1] + cd[0][3] / 2 - 12, 'al final', FB, italic=True, fill=TE)
y = leyenda(s, y + 34, [(INK, None, 'secuencia'), (VE, None, 'relación entre proceso y proyecto'), (INK, '6,5', 'salida no conforme')])
y = nota(s, y + 10, 'Continúa en la página siguiente: de lo entregado al valor público y los niveles de medición.', FB, INK2)
cierra(s, y, 'c4_contraste_a1.svg')

# ============================================================ A2
FB, FT = 27.5, 29
s = nuevo(); y = titulo(s, 0, 'A. De la actividad municipal a los productos, servicios y resultados (2 de 2)')
y = seccion(s, y + 4, 'De lo entregado al valor público')
y, cr = fila(s, y + 16, [('Productos y servicios entregados', 'cobertura y cantidad', AZt, AZ), ('Resultados', 'cambios en la situación de las personas', TEt, TE),
                         ('Impactos', 'efectos más amplios y duraderos en el cantón', TEt, TE)], flechas=True, gap=40)
xi, yi, wi, hi = cr[2]
flecha(s, f'M {xi + wi * 0.75} {y + 2} L {xi + wi * 0.75} {y + 42}')
vp = ('Valor público: "capacidad de la Administración Pública para dar respuesta a problemas relevantes de la población en el marco del desarrollo sostenible, '
      'ofreciendo bienes y servicios eficientes, de calidad e inclusivos, promoviendo oportunidades, dentro de un contexto democrático" (Ley 10159, art. 5, inciso w)')
ych = y
y, cv = fila(s, y + 46, [(None, 'Factores externos y otros actores: otras instituciones, la economía, el clima, la conducta de la propia población', 'white', AM, '5,4'),
                         ('Contribución al valor público', vp, VEt, VE)], widths=[340, 796], gap=24)
xf, yf_, wf, hf = cv[0]; xv, yv, wv, hv = cv[1]
ym = ych + 20
flecha(s, f'M {xf + wf / 2} {yf_ - 2} L {xf + wf / 2} {ym} L {cr[2][0] + cr[2][2] * 0.25} {ym} L {cr[2][0] + cr[2][2] * 0.25} {ych + 3}', col=AM, sw=2.5, dash='5,4')
flecha(s, f'M {cr[1][0] + cr[1][2] / 2} {ym} L {cr[1][0] + cr[1][2] / 2} {ych + 3}', col=AM, sw=2.5, dash='5,4')
flecha(s, f'M {xf + wf + 2} {yf_ + hf / 2} L {xv - 3} {yf_ + hf / 2}', col=AM, sw=2.5, dash='5,4')
y = nota(s, y + 34, 'En esta cadena, cada flecha significa «contribuye a», no «causa». Ninguna salida genera por sí sola valor público; '
         'una mayor cantidad de productos no implica necesariamente mejores resultados, ni la cobertura equivale al impacto.')
y = seccion(s, y + 8, 'Tres niveles de medición: se relacionan, no se confunden')
y, _ = fila(s, y + 16, [('Desempeño individual', 'metas cuantitativas de productos y servicios asignados a la persona servidora, con plazos de entrega y tiempos estimados (Ley 2166, arts. 47-48; Ley 10159, arts. 28-29)', GRt, GR, None, INK),
                        ('Desempeño del proceso', 'calidad, tiempos, cumplimiento, capacidad, eficacia y eficiencia del proceso; puede involucrar a una o varias personas y dependencias', AZt, AZ),
                        ('Desempeño institucional', 'objetivos, planes y políticas cumplidos, resultados y contribución al valor público; influyen factores externos', VEt, VE)])
y = leyenda(s, y + 34, [(INK, None, 'contribuye a'), (AM, '5,4', 'influencia externa')])
y = nota(s, y + 8, 'Las obligaciones de la ley para el trabajo individual se muestran en el panel B.')
y = fuentes(s, y, 'Fuentes: Bravo Carrasco (2009, pp. 27-30); Beltrán Sanz et al. (2002, pp. 14, 30-31, 34, 38); Mallar (2010, sección Elementos del proceso); '
            'Ley 2166, arts. 47-48; Ley 10159, arts. 5, inciso w, y 28-29.')
cierra(s, y, 'c4_contraste_a2.svg')

# ============================================================ B: obligaciones
FB, FT = 18, 20
CW = 372; GX = 22; CX = [20, 20 + CW + GX, 20 + 2 * (CW + GX)]
GRAVE = 'incumplimiento tipificado legalmente como falta grave; su determinación requiere procedimiento y responsabilidad acreditada'

def ob_h(tit, body, base, grave=False, w=CW):
    h = 30 + len(wrap(tit, 19, w - 64)) * 19 * 1.15 + 12 + len(wrap(body, FB, w - 28)) * FB * 1.25 + 14 + len(wrap(base, FB, w - 28)) * FB * 1.25 + 16
    if grave: h += len(wrap(GRAVE, 17.5, w - 52)) * 17.5 * 1.2 + 30
    return h

def ob(s, n, x, y, tit, body, base, grave=False, stroke=AZ, w=CW, h=None):
    h = h or ob_h(tit, body, base, grave, w)
    box(s, x, y, w, h, None, None, fill='white', stroke=stroke, r=10, sw=2.5)
    s.add(f'<circle cx="{x + 24}" cy="{y + 26}" r="17" fill="{stroke}"/>'); text(s, x + 24, y + 33, str(n), 19, bold=True, fill='white')
    yy = y + 33; yy += text(s, x + 50, yy, tit, 19, anchor='start', bold=True, fill=stroke, width=w - 64, lh=1.15)
    yy += 10; yy += text(s, x + 14, yy + 6, body, FB, anchor='start', fill=INK2, width=w - 28)
    yy += 10; yy += text(s, x + 14, yy + 6, base, FB, anchor='start', italic=True, fill=INK, width=w - 28)
    if grave:
        hg = len(wrap(GRAVE, 17.5, w - 52)) * 17.5 * 1.2 + 18
        box(s, x + 14, y + h - hg - 12, w - 28, hg, None, None, fill=ROt, stroke=RO, r=6, sw=1.5)
        text(s, x + w / 2, y + h - hg + 9, GRAVE, 17.5, bold=True, fill=RO, width=w - 52, lh=1.2)
    return (x, y, w, h)

def cabecera(s, y):
    for i, t in enumerate(['Al inicio del año', 'Durante el año, cada día', 'Durante el año y al cierre']):
        box(s, CX[i], y, CW, 42, None, None, fill=INK, stroke=INK, r=6, sw=1); text(s, CX[i] + CW / 2, y + 28, t, 19, bold=True, fill='white')
    return y + 54

def carril(s, y, h, t, f, c):
    s.add(f'<rect x="12" y="{y}" width="{W - 24}" height="{h}" rx="10" fill="{f}" fill-opacity="0.35" stroke="{c}" stroke-width="2"/>')
    text(s, 26, y + 30, t, 20, anchor='start', bold=True, fill=c)

def mid(b, side):
    x, y, w, h = b
    return {'b': (x + w / 2, y + h), 't': (x + w / 2, y), 'r': (x + w, y + h / 2), 'l': (x, y + h / 2)}[side]

LEY_B = [(INK, None, 'secuencia'), (VE, None, 'soporte'), (OR, '8,6', 'información y mejora')]

# ------------------------------------------------------------ B1
s = nuevo(1700); y = titulo(s, 0, 'B. Las obligaciones de la ley: quién hace qué, cuándo y con qué consecuencia (1 de 2)',
                            'Ley 2166, arts. 47 y 48 (L2166) · Ley 10159, arts. 27, 28 y 29 (L10159)')
y = cabecera(s, y + 8)
# carril superior
d1 = ('Definir procesos, proyectos, productos y servicios', 'de la dependencia, conforme a la normativa vigente y a los planes estratégicos institucionales', 'L2166, art. 47 · L10159, art. 28')
mid_t = 'para homogeneizar métodos de evaluación y sistemas de información, «con las salvedades respectivas» (L2166, art. 47; L10159, art. 28). En la municipalidad rige su autonomía.'
h1 = max(ob_h(*d1), need_h('Lineamientos de Mideplán', mid_t, CW, 19, FB, pad=30))
yc = y; ysup = y; carril(s, yc, h1 + 62, 'Superior de la dependencia', GRt, GR)
b1 = ob(s, 1, CX[0], yc + 46, *d1, stroke=INK, h=h1)
box(s, CX[2], yc + 46, CW, h1, 'Lineamientos de Mideplán', mid_t, fill='white', stroke=GR, tcol=INK, tfs=FT - 1, bfs=FB, r=10, sw=2, dash='5,4')
y = yc + h1 + 62 + 12
# carril jefatura
d2 = ('Distribuir a todo el personal', 'asignar y distribuir a todas las personas servidoras entre los procesos, proyectos, productos y servicios de la dependencia', 'L2166, art. 48 · L10159, art. 29')
d3 = ('Fijar metas individuales', 'de productos y servicios prestados, vinculadas a los procesos y proyectos de la dependencia', 'L2166, art. 47 · L10159, art. 28')
d4 = ('Indicadores, plazos y tiempos', 'indicadores cuantitativos de cumplimiento de metas; plazos de entrega y tiempo estimado de elaboración', 'L2166, arts. 47-48 · L10159, arts. 28-29')
d8 = ('Dar seguimiento al plan anual', 'cada superior jerárquico sigue el plan de trabajo anual con la información del sistema', 'L2166, art. 48 · L10159, art. 29')
d9 = ('Evaluar objetivamente', 'individual: metas de productos y servicios asignados. Niveles directivos: metas y objetivos institucionales. Instrumento objetivo, sin injerencia política ni persecución, al servicio de la mejora continua de la gestión pública y del desempeño y desarrollo integral de las personas servidoras públicas.', 'L10159, arts. 27-28 · L2166, art. 47')
G = 30
hcol0 = ob_h(*d2) + ob_h(*d3) + ob_h(*d4) + 2 * G
hcol2 = ob_h(*d8, grave=True) + ob_h(*d9) + G
hj = max(hcol0, hcol2)
yc = y; carril(s, yc, hj + 62, 'Jefatura y superior jerárquico de cada persona', AZt, AZ)
yy = yc + 46; bs = []
for k, d in zip((2, 3, 4), (d2, d3, d4)):
    b = ob(s, k, CX[0], yy, *d); bs.append(b); yy += b[3] + G
b8 = ob(s, 8, CX[2], yc + 46, *d8, grave=True)
b9 = ob(s, 9, CX[2], b8[1] + b8[3] + G, *d9)
nota(s, yc + 46 + hj / 2 - 40, 'Lo que se fija al inicio del año (2, 3 y 4) es lo que después se registra, se sigue y se evalúa (8 y 9).', 19, AZ, width=CW - 30, x=CX[1] + CW / 2)
y = yc + hj + 62
for a_, b_ in ((b1, bs[0]), (bs[0], bs[1]), (bs[1], bs[2]), (b8, b9)):
    (x1, y1), (x2, y2) = mid(a_, 'b'), mid(b_, 't'); flecha(s, f'M {x1} {y1 + 2} L {x2} {y2 - 3}')
# mejora continua: de 9 vuelve a 1
x9, y9, w9, h9 = b9; x1_, y1_, w1_, h1_ = b1
flecha(s, f'M {x9 + w9 + 2} {y9 + h9 / 2} L {W - 5} {y9 + h9 / 2} L {W - 5} {ysup - 6} L {x1_ + w1_ + 40} {ysup - 6} L {x1_ + w1_ + 40} {y1_ + 30} L {x1_ + w1_ + 3} {y1_ + 30}', col=OR, dash='8,6', sw=2.5)
x4, y4, w4, h4 = bs[2]
y = y + 30
t5 = '↓ 5. Cada persona ejecuta lo asignado (página siguiente)'
t67 = '↑ 6 y 7. El registro diario de cada persona alimenta el seguimiento (página siguiente)'
hcn = max(need_h(None, t5, CW, FT, FB, pad=28), need_h(None, t67, CW, FT, FB, pad=28))
box(s, CX[0], y, CW, hcn, None, t5, fill='white', stroke=TE, bfs=FB, r=8, sw=2, dash='5,4')
flecha(s, f'M {x4 + w4 / 2} {y4 + h4 + 2} L {x4 + w4 / 2} {y - 3}')
box(s, CX[1], y, CW, hcn, None, t67, fill='white', stroke=OR, bfs=FB, r=8, sw=2, dash='5,4')
xr = CX[1] + CW - 14
flecha(s, f'M {xr} {y - 2} L {xr} {b8[1] + 60} L {CX[2] - 3} {b8[1] + 60}', col=OR, dash='8,6', sw=2.5)
y = nota(s, y + hcn + 34, 'mejora continua (L10159, art. 27): lo evaluado vuelve a definir los procesos, proyectos, productos y servicios (1)', FB, OR)
y = leyenda(s, y + 20, LEY_B)
cierra(s, y, 'c4_contraste_b1.svg')

# ------------------------------------------------------------ B2
s = nuevo(1700); y = titulo(s, 0, 'B. Las obligaciones de la ley: quién hace qué, cuándo y con qué consecuencia (2 de 2)',
                            'Ley 2166, arts. 47 y 48 (L2166) · Ley 10159, arts. 27, 28 y 29 (L10159)')
y = cabecera(s, y + 8)
d5 = ('Ejecutar el trabajo asignado', 'los procesos, proyectos, productos y servicios asignados particularmente, en sus plazos y tiempos, con dedicación, intensidad y calidad', 'L10159, art. 29 · CM, art. 156, inciso b')
d6 = ('Registrar a diario', 'las actividades vinculadas a los procesos, proyectos y productos, y el cumplimiento de plazos y tiempos', 'L2166, art. 48 · L10159, art. 29')
d7 = ('Mantener al día la información', 'necesaria para evaluar su desempeño, según lo asignado, sus plazos y tiempos; incluido todo el nivel directivo', 'L2166, art. 48 · L10159, art. 29')
cond = 'el sistema se alimenta exclusivamente durante la jornada laboral (L10159, art. 29). La Ley 2166 no contiene esta condición.'
h67 = ob_h(*d6) + ob_h(*d7, grave=True) + G + 40
hp = max(h67, ob_h(*d5) + 80)
yc = y; carril(s, yc, hp + 62, 'Cada persona servidora, incluido el nivel directivo', TEt, TE)
box(s, CX[0], yc + 46, CW, 60, None, '↓ viene de 4: cada persona recibe su asignación', fill='white', stroke=AZ, bfs=FB, r=8, sw=2, dash='5,4')
b5 = ob(s, 5, CX[0], yc + 46 + 84, *d5, stroke=TE)
flecha(s, f'M {CX[0] + CW / 2} {yc + 46 + 62} L {CX[0] + CW / 2} {b5[1] - 3}')
s.add(f'<rect x="{CX[1] - 10}" y="{yc + 38}" width="{CW + 20}" height="{h67 + 10}" rx="12" fill="{AMt}" stroke="{AM}" stroke-width="2.5" stroke-dasharray="7,5"/>')
b6 = ob(s, 6, CX[1], yc + 58, *d6, stroke=TE)
b7 = ob(s, 7, CX[1], b6[1] + b6[3] + G, *d7, grave=True, stroke=TE)
hc = need_h('Condición de 6 y 7', cond, CW, 19, FB, pad=34)
bc = (CX[2], b6[1] + 40, CW, hc)
box(s, *bc, 'Condición de 6 y 7', cond, fill=AMt, stroke=AM, tcol=AM, tfs=FT - 1, bfs=FB, r=10, sw=2.5, dash='7,5')
flecha(s, f'M {CX[2] - 3} {bc[1] + hc / 2} L {CX[1] + CW + 13} {bc[1] + hc / 2}', col=AM, sw=2.5)
flecha(s, f'M {b5[0] + b5[2] + 2} {b6[1] + 50} L {CX[1] - 13} {b6[1] + 50}')
flecha(s, f'M {b6[0] + b6[2] / 2} {b6[1] + b6[3] + 2} L {b7[0] + b7[2] / 2} {b7[1] - 3}')
box(s, CX[2], bc[1] + hc + 40, CW, 70, None, '↑ va a 8: información del registro para el seguimiento', fill='white', stroke=OR, bfs=FB, r=8, sw=2, dash='5,4')
flecha(s, f'M {CX[1] + CW + 13} {b7[1] + b7[3] / 2} L {CX[2] + CW / 2} {b7[1] + b7[3] / 2} L {CX[2] + CW / 2} {bc[1] + hc + 113}', col=OR, dash='8,6', sw=2.5)
y = yc + hp + 62 + 12
hs = need_h('Establecer y poner a disposición el sistema informático', 'para el seguimiento regular y frecuente del plan de trabajo (L2166, art. 48; L10159, art. 29)', 2 * CW + GX, 20, FB, pad=34)
carril(s, y, hs + 62, 'Administración municipal', VEt, VE)
box(s, CX[0], y + 46, 2 * CW + GX, hs, 'Establecer y poner a disposición el sistema informático', 'para el seguimiento regular y frecuente del plan de trabajo (L2166, art. 48; L10159, art. 29)', fill='white', stroke=VE, tcol=VE, tfs=20, bfs=FB, r=10, sw=2.5)
nota(s, y + 46 + hs / 2 - 10, 'el sistema recibe el registro diario de cada persona (6 y 7)', FB, VE, width=CW - 20, x=CX[2] + CW / 2)
flecha(s, f'M {CX[1] + CW / 2} {y + 44} L {CX[1] + CW / 2} {b7[1] + b7[3] + 3}', col=VE)
y = y + hs + 62
y = nota(s, y + 30, 'Registrar una actividad no acredita, por sí solo, el cumplimiento de una meta: la meta se acredita con la salida asignada y su evidencia. '
         'La ley vincula el registro a procesos, proyectos y productos; la asignación, las metas y la evaluación incluyen además los servicios. '
         'Los artículos 48 (L2166) y 29 (L10159) tipifican esos incumplimientos como falta grave; su determinación requiere el procedimiento correspondiente '
         'y la acreditación de responsabilidad (L10159, art. 29; LGAP, art. 211). Una evaluación desfavorable no es por sí misma responsabilidad disciplinaria (L10159, art. 21).')
yl = y + 30
box(s, 24, yl - 16, 44, 24, None, None, fill=ROt, stroke=RO, r=4, sw=1.5); text(s, 78, yl + 2, 'falta grave tipificada en la ley', FB, anchor='start', fill=INK2)
box(s, 420, yl - 16, 44, 24, None, None, fill=AMt, stroke=AM, r=4, sw=1.5, dash='5,4'); text(s, 474, yl + 2, 'condición transversal', FB, anchor='start', fill=INK2)
y = leyenda(s, yl + 40, LEY_B)
cierra(s, y, 'c4_contraste_b2.svg')
