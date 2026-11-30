"""Figura 9 (v6, 29-11-2026), versión legible en cuatro páginas, con el mismo contenido de la v5.
A1: qué es un proceso y cómo funciona. A2: responsabilidades, niveles y ciclo de gestión.
B1: fundamento jurídico y finalidad. B2: sistema de procesos, auditoría interna y criterios de evaluación."""
exec(open('/home/claude/adenda_scripts/fig_legibles_base.py').read())

# ============================================================ A1
s = nuevo(); y = titulo(s, 0, 'A. Qué es un proceso, cómo funciona y cómo se gestiona (1 de 2)')
defi = ('Conjunto de actividades e interacciones, ordenadas y repetitivas, que transforma entradas en salidas que agregan valor a sus '
        'destinatarios. Lo realizan personas organizadas, con tecnología de apoyo e información (Bravo Carrasco, 2009, p. 27; Zaratiegui, 1999, '
        'p. 82; Medina León et al., 2009, p. 69). Tiene un responsable y se administra con el ciclo de Deming; cruza los límites entre '
        'dependencias; responde al qué y no al cómo; es dinámico y depende de los recursos, la habilidad y la motivación del personal '
        '(Medina León et al., 2009, pp. 68-69). Cada vez que se activa atiende una solicitud o transacción, y el tiempo es su variable crítica (Bravo Carrasco, 2009, p. 27).')
y, _ = fila(s, y + 10, [('Proceso', defi, AZt, AZ)], tfs=FT + 2)
y = seccion(s, y + 8, 'Dirección y control del proceso')
y, ctl = fila(s, y + 12, [('Objetivo (misión) y alcance', 'para qué existe; primera y última actividad; límites', AZt, AZ),
                          ('Requisitos legales y técnicos', 'Constitución, leyes, reglamentos, acuerdos y normas técnicas adoptadas', AZt, AZ),
                          ('Riesgos y controles', 'valoración del riesgo y actividades de control (Ley 8292, arts. 14 y 18)', AZt, AZ)])
yctl = y
y += 40
y, anat = fila(s, y, [('Proveedores', 'internos: otros procesos y dependencias. Externos: personas solicitantes, instituciones, contratistas', GRt, GR, None, INK),
                      ('Entradas', 'lo que se trata o transforma: solicitudes, documentos, información del caso, materiales', GRt, GR, None, INK),
                      ('Actividades del proceso', 'cruzan dependencias: la jerarquía no cambia, el flujo es horizontal. Alto nivel: no describe un procedimiento.', AZt, AZ),
                      ('Salidas', 'intermedias o finales: bienes, servicios, información, documentos, decisiones. Agregan valor a quien las recibe', AZm, AZ),
                      ('Destinatarios', 'internos: otro proceso u oficina. Externos: la persona y la colectividad', TEt, TE)],
               gap=22, flechas=True, tfs=FT - 1)
# carriles de dependencias
xa, ya, wa, ha = anat[2]
for k, (x, yy, w, h) in enumerate(ctl):
    xt = xa + wa * (0.25 + 0.25 * k)
    flecha(s, f'M {x + w / 2} {yctl + 2} L {x + w / 2} {yctl + 16} L {xt} {yctl + 16} L {xt} {ya - 3}', col=AZ, sw=2.5)
flecha(s, f'M {xa + wa / 2} {y + 2} L {xa + wa / 2} {y + 30}', col=AZ)
y += 34
y = seccion(s, y, 'Las actividades cruzan dependencias', None)
y0 = y + 14; lh = 70
for i, l in enumerate(['Dependencia A', 'Dependencia B', 'Dependencia C']):
    yy = y0 + i * lh
    s.add(f'<rect x="20" y="{yy}" width="{W - 40}" height="{lh}" fill="{"white" if i % 2 == 0 else "#EEF4FA"}" stroke="{AZm}" stroke-width="1.5"/>')
    text(s, 32, yy + 26, l, FB, anchor='start', italic=True, fill=INK2)
def act(x, yy):
    box(s, x, yy, 170, 46, None, None, fill='white', stroke=AZ, r=8, sw=2); text(s, x + 85, yy + 30, 'Actividad', FB, fill=INK)
a1 = (260, y0 + 12); a2 = (470, y0 + lh + 12); a4 = (900, y0 + 2 * lh + 12)
act(*a1); act(*a2); act(*a4)
dcx, dcy = 760, y0 + lh + 35
diamond(s, dcx, dcy, 140, 62, 'Decide', fs=FB, fill=AMt, stroke=AM)
flecha(s, f'M {a1[0] + 85} {a1[1] + 48} L {a1[0] + 85} {a2[1] + 23} L {a2[0] - 4} {a2[1] + 23}', sw=2.5)
flecha(s, f'M {a2[0] + 172} {a2[1] + 23} L {dcx - 74} {dcy}', sw=2.5)
flecha(s, f'M {dcx} {dcy + 32} L {dcx} {a4[1] + 23} L {a4[0] - 4} {a4[1] + 23}', sw=2.5)
flecha(s, f'M {dcx} {dcy - 32} L {dcx} {y0 + lh + 5} L {a2[0] + 110} {y0 + lh + 5} L {a2[0] + 110} {a2[1] - 2}', sw=2, dash='6,5')
text(s, dcx + 10, a4[1] + 18, 'sí', FB, anchor='start', italic=True, fill=INK2)
text(s, dcx + 80, y0 + lh + 26, 'no: corregir', FB, anchor='start', italic=True, fill=INK2)
y = y0 + 3 * lh + 30
y, rec = fila(s, y, [('Mejora continua (PHVA)', 'planificar, hacer, verificar, actuar: corregir, prevenir, ajustar y mejorar (Beltrán Sanz et al., 2002, p. 46)', 'white', OR, '7,5'),
                     ('Recursos que ejecutan el proceso', 'personas · materiales e infraestructura · tecnologías y sistemas · información de apoyo. No son lo que se transforma (Mallar, 2010).', VEt, VE),
                     ('Indicadores', 'de entrada, de proceso y de salida, y variables de control que el responsable puede ajustar (Beltrán Sanz et al., 2002, pp. 30, 35). Miran el rendimiento del proceso o la percepción de quien lo recibe (Arias Coello, s. f., p. 6)', 'white', VE, '7,5')])
x3, y3, w3, h3 = rec[2]; x1, y1, w1, h1 = rec[0]
x2_, y2_, w2_, h2_ = rec[1]
for xx in (x2_ + w2_ * 0.3, x2_ + w2_ * 0.7): flecha(s, f'M {xx} {y2_ - 2} L {xx} {y0 + 3 * lh + 3}', col=VE, sw=2.5)
flecha(s, f'M {x1 + w1 / 2} {y1 - 2} L {x1 + w1 / 2} {y0 + 3 * lh + 3}', col=OR, sw=2.5, dash='8,6')
flecha(s, f'M {x3 + w3 / 2} {y + 2} L {x3 + w3 / 2} {y + 26} L {x1 + w1 / 2} {y + 26} L {x1 + w1 / 2} {y + 4}', col=OR, dash='8,6', sw=2.5)
y = nota(s, y + 58, 'retroalimentación: lo que se mide vuelve a la gestión del proceso', FB, OR)
y = leyenda(s, y + 18)
y = nota(s, y + 10, 'Continúa en la página siguiente: responsabilidades, niveles y ciclo de gestión.', FB, INK2)
cierra(s, y, 'c4_proceso_a1.svg')

# ============================================================ A2
FB, FT = 19.5, 22
s = nuevo(); y = titulo(s, 0, 'A. Qué es un proceso, cómo funciona y cómo se gestiona (2 de 2)')
y = seccion(s, y + 4, 'Quién responde por el proceso')
y, _ = fila(s, y + 12, [('Superior jerárquico', 'atribución jurídica: define los procesos, proyectos, productos y servicios de su dependencia (Ley 2166, art. 47; Ley 10159, art. 28)', GRt, GR, None, INK),
                        (None, 'Pueden coincidir o no: depende de la estructura, las competencias, el alcance del proceso y la designación. Si el proceso cruza varias dependencias, se coordina sin cambiar la jerarquía (CM, art. 17, inciso a).', 'white', GR, '5,4'),
                        ('Responsable o dueño del proceso', 'figura de gestión: vela por el resultado de principio a fin y promueve la mejora, con las atribuciones que la institución le confiera (Bravo Carrasco, 2009, p. 30; Beltrán Sanz et al., 2002, p. 30)', AZt, AZ)])
y = seccion(s, y + 14, 'Niveles', 'el procedimiento de trabajo describe cualquiera de ellos en detalle (Bravo Carrasco, 2009, pp. 27-29; Arias Coello, s. f., pp. 3-4)')
y, _ = fila(s, y + 10, [(n, None, 'white', GR, None, INK) for n in ['Macroproceso', 'Proceso', 'Subproceso', 'Actividad', 'Tarea']], flechas=True, gap=34, tfs=FT, hmin=64)
y = seccion(s, y + 14, 'Ciclo de gestión del proceso', 'síntesis del libro a partir de Beltrán Sanz et al. (2002), Bravo Carrasco (2009) y Medina León et al. (2009); cada paso cita su fuente')
cy = [('1. Identificar y ordenar', 'inventario de procesos, secuencia e interacciones; mapa junto con el plan (Beltrán Sanz et al., 2002, p. 20; Medina León et al., 2009, p. 70)'),
      ('2. Describir', 'diagrama y ficha: propietario, misión, alcance (dónde empieza, qué incluye, dónde termina), entradas y proveedores, salidas y destinatarios, inspecciones, variables de control, indicadores y registros (Beltrán Sanz et al., 2002, pp. 25-30; Zaratiegui, 1999, p. 85; Arias Coello, s. f., p. 22)'),
      ('3. Ejecutar y controlar', 'operar según lo descrito; verificar requisitos en entradas, fases intermedias y salidas (Beltrán Sanz et al., 2002, p. 31)'),
      ('4. Seguir y medir', 'indicadores comparables en el tiempo: capacidad, eficacia y eficiencia (Beltrán Sanz et al., 2002, pp. 33-38)'),
      ('5. Mejorar o rediseñar', 'PHVA para cambios graduales; rediseño para cambios mayores (Beltrán Sanz et al., 2002, p. 45; Bravo Carrasco, 2009, p. 45)')]
# dos filas: 1-3 y 4-5
yA, c1 = fila(s, y + 14, [(a, b, AZt, AZ) for a, b in cy[:3]], flechas=True, gap=30)
yB, c2 = fila(s, yA + 50, [(cy[3][0], cy[3][1], AZt, AZ), (cy[4][0], cy[4][1], 'white', OR, '7,5')], flechas=True, gap=30, x0=210, total=780)
x, yy, w, h = c1[2]; xb, yb, wb, hb = c2[0]
flecha(s, f'M {x + w / 2} {yA + 2} L {x + w / 2} {yA + 24} L {xb + wb / 2} {yA + 24} L {xb + wb / 2} {yb - 3}')
x5, y5, w5, h5 = c2[1]; xa, ya_, wa, ha = c1[0]
flecha(s, f'M {x5 + w5 + 2} {y5 + h5 / 2} L {W - 24} {y5 + h5 / 2} L {W - 24} {c1[0][1] - 22} L {xa + wa / 2} {c1[0][1] - 22} L {xa + wa / 2} {c1[0][1] - 3}', col=OR, dash='8,6', sw=2.5)
y = nota(s, yB + 40, 'La gestión de procesos es un proceso continuo (Bravo Carrasco, 2009, p. 55). Toda mejora actúa sobre dos dimensiones: la duración del proceso y la relación entre salidas y entradas (Bravo Carrasco, 2009, p. 49).')
y = leyenda(s, y + 22, [(INK, None, 'flujo de trabajo'), (OR, '8,6', 'retroalimentación y mejora')])
y = fuentes(s, y + 6, 'Fuentes: Bravo Carrasco (2009, pp. 27-30, 45, 49, 55); Beltrán Sanz et al. (2002, pp. 20, 25-35, 45-46); Medina León et al. (2009, pp. 68-70); Zaratiegui (1999, pp. 82, 85); Arias Coello (s. f., pp. 3-4, 6, 22); '
            'Mallar (2010, sección Elementos del proceso); Función Pública (2020, p. 56); Ley 2166, art. 47; Ley 10159, art. 28; Ley 8292, arts. 14 y 18; CM, art. 17, inciso a.')
cierra(s, y, 'c4_proceso_a2.svg')

# ============================================================ B1
FB, FT = 25.5, 27
s = nuevo(); y = titulo(s, 0, 'B. Fundamento jurídico y sistema de procesos de una municipalidad (1 de 2)', 'El fundamento, en el orden de la obra')
LJ = [('1. Constitución Política', 'arts. 9, 191, 192, 11, 51, 50 y 56: gobierno responsable, eficiencia, idoneidad, evaluación de resultados y rendición de cuentas, protección especial, bienestar, trabajo digno'),
      ('2. Ley General de la Administración Pública (Ley 6227)', 'arts. 113, 114, 10 y 9: interés público, servicio a cada persona sin trabas injustificadas, interpretación según el fin público, integración del ordenamiento'),
      ('3. Ley 8422', 'art. 3: necesidades colectivas prioritarias atendidas de forma planificada, regular, eficiente, continua e igualitaria; legalidad, eficacia, economía, eficiencia y rendición de cuentas'),
      ('4. Ley 10159, Marco de Empleo Público', 'arts. 1; 4, incisos d, g, h e i; 5, inciso w: eficiencia y eficacia en bienes y servicios, excelencia, modernidad, interés general, participación, evaluación de resultados, valor público'),
      ('5. Régimen municipal', 'CP, arts. 169-175; CM, arts. 17, 13, 156 y 157: intereses y servicios locales, autonomía, presupuesto, competencias de la Alcaldía y del Concejo, deberes y prohibiciones del personal'),
      ('6. El trabajo', 'Ley 2166, arts. 47-48; Ley 10159, arts. 27-29, y en lo pertinente 13, 31 y 33: definir, asignar, registrar, seguir y evaluar el trabajo; condiciones de trabajo seguras; trabajo real')]
y += 10
for k in range(0, 6, 2):
    y, cj = fila(s, y, [(t, b, AZt, AZ) for t, b in LJ[k:k + 2]], flechas=True, gap=40, col_flecha=AZ)
    if k < 4:
        x, yy, w, h = cj[1]; x0_, _, w0, _ = cj[0]
        flecha(s, f'M {x + w / 2} {y + 2} L {x + w / 2} {y + 18} L {x0_ + w0 / 2} {y + 18} L {x0_ + w0 / 2} {y + 34}', col=AZ, sw=2.5)
        y += 38
y, _ = fila(s, y + 24, [(None, 'Finalidad: satisfacer el interés público y administrar los intereses y servicios locales, con autonomía, legalidad, eficiencia, eficacia, excelencia, dignidad humana, rendición de cuentas y generación de valor público.', TEt, TE)], bfs=FB + 1)
crit = ('Legalidad (CP, art. 11; LGAP, art. 11) · Calidad técnica (LGAP, art. 16) · Continuidad, eficiencia, adaptación e igualdad (LGAP, art. 4) · '
        'Accesibilidad (Ley 7600, art. 4) · Oportunidad: plazos legales y de entrega (Ley 10159, art. 29) · Eficacia y economía (Ley 8422, art. 3) · '
        'Satisfacción de las personas usuarias, cuando corresponda. La satisfacción mide la calidad del servicio y no sustituye la legalidad: una denegatoria motivada puede ser una salida conforme.')
y, _ = fila(s, y + 24, [('Con qué se evalúa un proceso municipal', crit, VEt, VE)])
y = leyenda(s, y + 34, [(AZ, None, 'orden de la obra')])
y = nota(s, y + 10, 'Continúa en la página siguiente: el sistema de procesos.', FB, INK2)
cierra(s, y, 'c4_proceso_b1.svg')

# ============================================================ B2
FB, FT = 20.5, 22.5
s = nuevo(); y = titulo(s, 0, 'B. Fundamento jurídico y sistema de procesos de una municipalidad (2 de 2)', 'Sistema de procesos (ejemplo ilustrativo)')
G = [('Estratégicos', 'Fijar políticas y prioridades del cantón · Planificar el desarrollo (plan de desarrollo, plan anual operativo) · Formular y aprobar el presupuesto con el plan · Dirigir y coordinar · Rendir cuentas', (AZm, AZ)),
     ('Sustantivos u operativos', 'Prestar servicios (residuos, aseo de vías, parques) · Resolver solicitudes (licencias, permisos) · Mantener la red vial cantonal · Proteger el ambiente · Atender otras necesidades según las competencias', (AZt, AZ)),
     ('De apoyo', 'Gestionar el talento humano · Contratar bienes, obras y servicios · Ejecutar y controlar el presupuesto · Gestionar tecnologías de información · Gestionar documentos · Administrar bienes municipales', (GRt, GR)),
     ('Evaluación y mejora', 'Medir resultados y desempeño · Valorar riesgos y verificar controles · Atender quejas y sugerencias · Proponer mejoras y darles seguimiento', (VEt, VE))]
XP = 200; GW = 190; BW = 560; XR = XP + GW + 10 + BW + 20
y += 18; yt = y; ys = []
for t, b, (f, c) in G:
    h = max(need_h(t, None, GW, FT, FB, pad=30), need_h(None, b, BW, FT, FB, pad=30))
    box(s, XP, y, GW, h, t, None, fill=f, stroke=c, tcol=c, tfs=FT, r=10, sw=3)
    box(s, XP + GW + 10, y, BW, h, None, b, fill=f, stroke=c, bfs=FB, r=10, sw=2)
    ys.append((y, h)); y += h + 58
yend = ys[-1][0] + ys[-1][1]
box(s, 20, yt, 160, yend - yt, 'Personas y colectividad', 'al inicio: necesidades, derechos, intereses, solicitudes, expectativas y problemas', fill=TEt, stroke=TE, tcol=TE, tfs=FT, bfs=FB, r=12, sw=3)
box(s, XR, yt, W - 20 - XR, yend - yt, 'Personas y colectividad', 'en la finalidad: servicios recibidos, derechos protegidos, bienestar, interés público y contribución al valor público (Ley 10159, art. 5, inciso w)', fill=TEt, stroke=TE, tcol=TE, tfs=FT, bfs=FB, r=12, sw=3)
for k in (0, 1): flecha(s, f'M 182 {ys[k][0] + ys[k][1] / 2} L {XP - 3} {ys[k][0] + ys[k][1] / 2}')
flecha(s, f'M {XP + GW + 10 + BW + 2} {ys[1][0] + ys[1][1] / 2} L {XR - 3} {ys[1][0] + ys[1][1] / 2}')
def entre(k): return ys[k][0] + ys[k][1], ys[k + 1][0]
a, b = entre(0); flecha(s, f'M 470 {a + 2} L 470 {b - 4}', col=AZ); text(s, 484, a + 36, 'orientan: planes, prioridades y presupuesto', FB, anchor='start', italic=True, fill=AZ)
a, b = entre(1); flecha(s, f'M 900 {b - 2} L 900 {a + 4}', col=VE); text(s, 886, a + 36, 'proveen recursos', FB, anchor='end', italic=True, fill=VE)
a, b = entre(2); flecha(s, f'M 470 {a + 2} L 470 {b - 4}', col=OR, dash='8,6'); text(s, 484, a + 36, 'datos de desempeño de todos los procesos', FB, anchor='start', italic=True, fill=OR)
flecha(s, f'M {XP} {ys[3][0] + ys[3][1] / 2} L {XP - 8} {ys[3][0] + ys[3][1] / 2} L {XP - 8} {yt - 14} L 330 {yt - 14} L 330 {yt - 3}', col=OR, dash='8,6', sw=2.5)
text(s, 344, yt - 20, 'información para decidir, corregir y mejorar', FB, anchor='start', italic=True, fill=OR)
xq = XR + (W - 20 - XR) / 2
flecha(s, f'M {xq} {yend + 2} L {xq} {yend + 26} L 900 {yend + 26} L 900 {yend + 4}', col=OR, dash='8,6', sw=2.5)
y = nota(s, yend + 54, 'quejas y opinión de las personas usuarias', FB, OR)
y, _ = fila(s, y + 10, [('Auditoría interna', 'fiscaliza con independencia funcional y de criterio (Ley 8292, art. 25); no forma parte de los procesos que audita', VIt, VI, '3,4')], x0=XP, total=XR - 20 - XP)
y = leyenda(s, y + 30)
y = nota(s, y + 8, 'Clasificación ilustrativa: cada municipalidad la adapta a sus competencias, servicios y estructura. Los procesos se nombran con verbos en infinitivo. '
         'El Concejo Municipal, la Alcaldía y las oficinas intervienen en los procesos según sus competencias (CM, arts. 13 y 17); no son procesos.')
y = fuentes(s, y, 'Fuentes: Bravo Carrasco (2009, p. 32); Beltrán Sanz et al. (2002, p. 22); Función Pública (2020, p. 59); CP, arts. 9, 11, 50, 51, 56, 169-175, 191 y 192; '
            'LGAP, arts. 4, 9-11, 16, 113 y 114; Ley 8422, art. 3; Ley 10159, arts. 1, 4, 5, 13, 27-29, 31 y 33; Ley 2166, arts. 47-48; CM, arts. 13, 17, 156 y 157; Ley 8292, art. 25; Ley 7600, art. 4.')
cierra(s, y, 'c4_proceso_b2.svg')
