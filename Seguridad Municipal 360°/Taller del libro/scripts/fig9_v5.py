"""Figura 9 (v5, 29-11-2026), en dos páginas.
Panel A: qué es un proceso según las fuentes (definición y rasgos), anatomía con valor agregado, proceso que cruza
dependencias, dirección y control, recursos, indicadores y variables de control, PHVA, responsabilidades,
niveles (macroproceso a tarea) y ciclo de gestión (identificar, describir, ejecutar, medir, mejorar o rediseñar).
Panel B: fundamento jurídico en el orden de la obra, finalidad, mapa de procesos municipal, auditoría interna
y criterios de evaluación con su base legal."""
import sys; sys.path.insert(0,'/home/claude/figuras')
from svglib import *
src=open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read()
exec(src.split('# =====')[0])
OR='#B07A12'
def nuevo():
    global MK; MK={}
def _mk(s,col):
    if col in MK: return MK[col]
    i=f'm{len(MK)}'; MK[col]=i
    s.add(f'<defs><marker id="{i}" markerWidth="13" markerHeight="13" refX="10" refY="6.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L13,6.5 L0,13 Z" fill="{col}"/></marker></defs>')
    return i
def flecha(s,d,col=INK,sw=3,dash=None):
    m=_mk(s,col); da=f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" marker-end="url(#{m})"{da}/>')
def tag(s,x,y,t,fs=14,col=INK2,anchor='middle',bold=False,width=10000):
    return text(s,x,y,t,fs,anchor=anchor,italic=not bold,bold=bold,fill=col,width=width)
def leyenda(s,yl):
    def ley(x,col,dash,t):
        flecha(s,f'M {x} {yl} L {x+46} {yl}',col=col,sw=2.5,dash=dash); text(s,x+54,yl+5,t,14,anchor='start',fill=INK2)
    ley(20,INK,None,'flujo de trabajo'); ley(220,AZ,None,'dirección, requisitos y control'); ley(530,VE,None,'recursos y apoyo'); ley(770,OR,'8,6','retroalimentación y mejora')

# =============================================================== PANEL A
nuevo(); s=SVG(W,1700)
text(s,W/2,34,'A. Qué es un proceso, cómo funciona y cómo se gestiona',24,bold=True)
defi=('Conjunto de actividades e interacciones, ordenadas y repetitivas, que transforma entradas en salidas que agregan valor a sus '
      'destinatarios. Lo realizan personas organizadas, con tecnología de apoyo e información (Bravo Carrasco, 2009, p. 27; Zaratiegui, 1999, '
      'p. 82; Medina León et al., 2009, p. 69). Tiene un responsable y se administra con el ciclo de Deming; cruza los límites entre '
      'dependencias; responde al qué y no al cómo; es dinámico y depende de los recursos, la habilidad y la motivación del personal '
      '(Medina León et al., 2009, pp. 68-69). Cada vez que se activa atiende una solicitud o transacción, y el tiempo es su variable crítica (Bravo Carrasco, 2009, p. 27).')
box(s,20,50,W-40,128,'Proceso',defi,fill=AZt,stroke=AZ,tcol=AZ,tfs=18,bfs=14,r=12,sw=2)
# dirección y control
ctl=[('Objetivo (misión) y alcance','para qué existe; primera y última actividad; límites'),
     ('Requisitos legales y técnicos','Constitución, leyes, reglamentos, acuerdos y normas técnicas adoptadas'),
     ('Riesgos y controles','valoración del riesgo y actividades de control (Ley 8292, arts. 14 y 18)')]
for k,(t,b) in enumerate(ctl):
    x=330+k*183
    box(s,x,196,177,112,t,b,fill=AZt,stroke=AZ,tcol=AZ,tfs=14,bfs=12.5,r=10,sw=2)
    flecha(s,f'M {x+88} 310 L {x+88} 334',col=AZ,sw=2.5)
yr=338; hr=262
cols=[(20,140,'Proveedores','internos: otros procesos y dependencias. Externos: personas solicitantes, instituciones, contratistas',GRt,GR),
      (180,135,'Entradas','lo que se trata o transforma: solicitudes, documentos, información del caso, materiales',GRt,GR),
      (888,140,'Salidas','intermedias o finales: bienes, servicios, información, documentos, decisiones. Agregan valor a quien las recibe',AZm,AZ),
      (1046,134,'Destinatarios','internos: otro proceso u oficina. Externos: la persona y la colectividad',TEt,TE)]
for x,w,t,b,f,c in cols: box(s,x,yr,w,hr,t,b,fill=f,stroke=c,tcol=c,tfs=17,bfs=13.5,r=12,sw=3)
box(s,330,yr,540,hr,None,None,fill=AZt,stroke=AZ,r=14,sw=3)
text(s,600,yr+26,'Actividades del proceso',18,bold=True,fill=AZ)
# carriles de dependencias
lanes=['Dependencia A','Dependencia B','Dependencia C']; ly0=yr+42; lh=52
for i,l in enumerate(lanes):
    y=ly0+i*lh
    s.add(f'<rect x="342" y="{y}" width="516" height="{lh}" fill="{"white" if i%2==0 else "#EEF4FA"}" stroke="{AZm}" stroke-width="1"/>')
    text(s,350,y+15,l,11,anchor='start',italic=True,fill=INK2)
def act(x,y,t):
    box(s,x,y,104,34,None,None,fill='white',stroke=AZ,r=7,sw=2); text(s,x+52,y+22,t,13,fill=INK2)
a1=(430,ly0+12); a2=(530,ly0+lh+12); a4=(745,ly0+2*lh+12)
act(*a1,'Actividad'); act(*a2,'Actividad'); act(*a4,'Actividad')
dcx,dcy=700,ly0+lh+26
diamond(s,dcx,dcy,86,46,'Decide',fs=12,fill=AMt,stroke=AM)
flecha(s,f'M {a1[0]+52} {a1[1]+36} L {a1[0]+52} {a2[1]+17} L {a2[0]-4} {a2[1]+17}',sw=2)
flecha(s,f'M {a2[0]+106} {a2[1]+17} L {dcx-46} {dcy}',sw=2)
flecha(s,f'M {dcx} {dcy+24} L {dcx} {a4[1]+17} L {a4[0]-4} {a4[1]+17}',sw=2)
flecha(s,f'M {dcx} {dcy-24} L {dcx} {ly0+lh+4} L {a2[0]+60} {ly0+lh+4} L {a2[0]+60} {a2[1]-2}',sw=1.8,dash='5,4')
tag(s,dcx+8,a4[1]+8,'sí',12,anchor='start'); tag(s,dcx+30,ly0+lh+14,'no: corregir',11.5,anchor='start')
tag(s,600,yr+hr-36,'Cruza dependencias: la jerarquía no cambia, el flujo es horizontal.',12.5)
tag(s,600,yr+hr-18,'Alto nivel: no describe un procedimiento.',12.5)
for x1,x2 in [(161,177),(316,327),(871,885),(1029,1043)]:
    flecha(s,f'M {x1} {yr+hr/2} L {x2} {yr+hr/2}')
flecha(s,f'M {a4[0]+106} {a4[1]+17} L 868 {a4[1]+17}',sw=2)
# recursos, PHVA, indicadores
yrec=yr+hr+26
box(s,330,yrec,540,100,'Recursos que ejecutan el proceso','personas · materiales e infraestructura · tecnologías y sistemas · información de apoyo. No son lo que se transforma (Mallar, 2010).',fill=VEt,stroke=VE,tcol=VE,tfs=16,bfs=13.5,r=10,sw=2)
for x in (420,600,780): flecha(s,f'M {x} {yrec-2} L {x} {yr+hr+4}',col=VE,sw=2.5)
box(s,888,yrec,292,100,'Indicadores','de entrada, de proceso y de salida, y variables de control que el responsable puede ajustar (Beltrán Sanz et al., 2002, pp. 30, 35)',fill='white',stroke=VE,tcol=VE,tfs=14.5,bfs=12.5,r=10,sw=2,dash='7,5')
box(s,20,yrec,290,100,'Mejora continua (PHVA)','planificar, hacer, verificar, actuar: corregir, prevenir, ajustar y mejorar (Beltrán Sanz et al., 2002, p. 46)',fill='white',stroke=OR,tcol=OR,tfs=16,bfs=12.5,r=10,sw=2,dash='7,5')
flecha(s,f'M 1115 {yr+hr+2} L 1115 {yrec-4}',col=OR,sw=2.5,dash='8,6')
flecha(s,f'M 1034 {yrec+104} L 1034 {yrec+120} L 165 {yrec+120} L 165 {yrec+104}',col=OR,sw=2.5,dash='8,6')
tag(s,600,yrec+138,'retroalimentación: lo que se mide vuelve a la gestión del proceso',14,col=OR)
flecha(s,f'M 290 {yrec-2} L 290 {yr+hr+14} L 350 {yr+hr+14} L 350 {yr+hr+4}',col=OR,sw=2.5,dash='8,6')
# responsabilidades
yres=yrec+156
box(s,20,yres,400,124,'Superior jerárquico','atribución jurídica: define los procesos, proyectos, productos y servicios de su dependencia (Ley 2166, art. 47; Ley 10159, art. 28)',fill=GRt,stroke=GR,tcol=INK,tfs=17,bfs=14,r=10,sw=2)
box(s,780,yres,400,124,'Responsable o dueño del proceso','figura de gestión: vela por el resultado de principio a fin y promueve la mejora, con las atribuciones que la institución le confiera (Bravo Carrasco, 2009, p. 30; Beltrán Sanz et al., 2002, p. 30)',fill=AZt,stroke=AZ,tcol=AZ,tfs=17,bfs=13,r=10,sw=2)
box(s,432,yres,336,124,None,'Pueden coincidir o no: depende de la estructura, las competencias, el alcance del proceso y la designación. Si el proceso cruza varias dependencias, se coordina sin cambiar la jerarquía (CM, art. 17, inciso a).',fill='white',stroke=GR,bfs=13,r=10,sw=1.5,dash='5,4')
# niveles
yn=yres+144
box(s,20,yn,W-40,56,None,None,fill=GRt,stroke=GR,r=10,sw=1.5)
niv=['Macroproceso','Proceso operativo','Actividad','Tarea']
x=40
text(s,x,yn+34,'Niveles:',15,anchor='start',bold=True)
x=130
for i,n in enumerate(niv):
    box(s,x,yn+12,150,32,None,None,fill='white',stroke=GR,r=6,sw=1.5); text(s,x+75,yn+33,n,13.5,fill=INK)
    if i<3: flecha(s,f'M {x+152} {yn+28} L {x+170} {yn+28}',sw=2)
    x+=175
tag(s,1170,yn+25,'el procedimiento describe cualquiera de ellos',12.5,anchor='end')
tag(s,1170,yn+43,'en detalle (Bravo Carrasco, 2009, pp. 27-29)',12.5,anchor='end')
# ciclo de gestión
yc=yn+92
text(s,W/2,yc-6,'Ciclo de gestión del proceso',20,bold=True)
text(s,W/2,yc+12,'síntesis del libro a partir de Beltrán Sanz et al. (2002), Bravo Carrasco (2009) y Medina León et al. (2009); cada paso cita su fuente',13,italic=True,fill=INK2)
cy=[('1. Identificar y ordenar','inventario de procesos, secuencia e interacciones; mapa junto con el plan (Beltrán Sanz et al., 2002, p. 20; Medina León et al., 2009, p. 70)'),
    ('2. Describir','diagrama y ficha: misión, responsable, límites, alcance, indicadores, variables de control (Beltrán Sanz et al., 2002, pp. 25-30; Zaratiegui, 1999, p. 85)'),
    ('3. Ejecutar y controlar','operar según lo descrito; verificar requisitos en entradas, fases intermedias y salidas (Beltrán Sanz et al., 2002, p. 31)'),
    ('4. Seguir y medir','indicadores comparables en el tiempo: capacidad, eficacia y eficiencia (Beltrán Sanz et al., 2002, pp. 33-38)'),
    ('5. Mejorar o rediseñar','PHVA para cambios graduales; rediseño para cambios mayores (Beltrán Sanz et al., 2002, p. 45; Bravo Carrasco, 2009, p. 45)')]
cw=212; x=20; ycb=yc+26
for k,(a,b) in enumerate(cy):
    box(s,x,ycb,cw,150,a,b,fill=AZt if k<4 else 'white',stroke=AZ if k<4 else OR,tcol=AZ if k<4 else OR,tfs=14.5,bfs=12,r=10,sw=2,dash=None if k<4 else '7,5')
    if k<4: flecha(s,f'M {x+cw+1} {ycb+75} L {x+cw+17} {ycb+75}')
    x+=cw+20
flecha(s,f'M {20+4*232+cw/2} {ycb+152} L {20+4*232+cw/2} {ycb+172} L {20+cw/2} {ycb+172} L {20+cw/2} {ycb+154}',col=OR,dash='8,6',sw=2.5)
tag(s,W/2,ycb+192,'La gestión de procesos es un proceso continuo (Bravo Carrasco, 2009, p. 55). Toda mejora actúa sobre dos dimensiones: la duración del proceso',13.5)
tag(s,W/2,ycb+210,'y la relación entre salidas y entradas (Bravo Carrasco, 2009, p. 49).',13.5)
yl=ycb+240
leyenda(s,yl)
yf=yl+34
for i,l in enumerate(['Fuentes: Bravo Carrasco (2009, pp. 27-30, 45, 49, 55); Beltrán Sanz et al. (2002, pp. 20, 25-35, 45-46); Medina León et al. (2009, pp. 68-70); Zaratiegui (1999, pp. 82, 85);',
                       'Mallar (2010, sección Elementos del proceso); Función Pública (2020, p. 56); Ley 2166, art. 47; Ley 10159, art. 28; Ley 8292, arts. 14 y 18; CM, art. 17, inciso a.']):
    text(s,W/2,yf+i*19,l,13,italic=True,fill=INK2)
s.h=int(yf+34); s.save(D+'c4_proceso_a.svg'); print('A',s.h)

# =============================================================== PANEL B
nuevo(); s=SVG(W,1700)
text(s,W/2,34,'B. Fundamento jurídico y sistema de procesos de una municipalidad',24,bold=True)
text(s,W/2,58,'El fundamento, en el orden de la obra',16,italic=True,fill=INK2)
LJ=[('1. Constitución Política','arts. 9, 191, 192, 11, 51, 50 y 56: gobierno responsable, eficiencia, idoneidad, evaluación de resultados y rendición de cuentas, protección especial, bienestar, trabajo digno'),
    ('2. Ley General de la Administración Pública (Ley 6227)','arts. 113, 114, 10 y 9: interés público, servicio a cada persona sin trabas injustificadas, interpretación según el fin público, integración del ordenamiento'),
    ('3. Ley 8422','art. 3: necesidades colectivas prioritarias atendidas de forma planificada, regular, eficiente, continua e igualitaria; legalidad, eficacia, economía, eficiencia y rendición de cuentas'),
    ('4. Ley 10159, Marco de Empleo Público','arts. 1; 4, incisos d, g, h e i; 5, inciso w: eficiencia y eficacia en bienes y servicios, excelencia, modernidad, interés general, participación, evaluación de resultados, valor público'),
    ('5. Régimen municipal','CP, arts. 169-175; CM, arts. 17, 13, 156 y 157: intereses y servicios locales, autonomía, presupuesto, competencias de la Alcaldía y del Concejo, deberes y prohibiciones del personal'),
    ('6. El trabajo','Ley 2166, arts. 47-48; Ley 10159, arts. 27-29, y en lo pertinente 13, 31 y 33: definir, asignar, registrar, seguir y evaluar el trabajo; condiciones de trabajo seguras; trabajo real')]
bw=370; bh=124; y=72
for k,(t,b) in enumerate(LJ):
    r,cidx=divmod(k,3); x=20+cidx*(bw+25)
    yy=y+r*(bh+22)
    box(s,x,yy,bw,bh,t,b,fill=AZt,stroke=AZ,tcol=AZ,tfs=14.5,bfs=12,r=10,sw=2)
    if cidx<2: flecha(s,f'M {x+bw+2} {yy+bh/2} L {x+bw+22} {yy+bh/2}',col=AZ,sw=2.5)
flecha(s,f'M {20+2*(bw+25)+bw/2} {y+bh+2} L {20+2*(bw+25)+bw/2} {y+bh+11} L {20+bw/2} {y+bh+11} L {20+bw/2} {y+bh+20}',col=AZ,sw=2.5)
yfin=y+2*(bh+22)
box(s,20,yfin,W-40,60,None,'Finalidad: satisfacer el interés público y administrar los intereses y servicios locales, con autonomía, legalidad, eficiencia, eficacia, excelencia, dignidad humana, rendición de cuentas y generación de valor público.',fill=TEt,stroke=TE,bfs=13.5,r=10,sw=2.5)
# mapa
y0=yfin+88
text(s,W/2,y0,'Sistema de procesos (ejemplo ilustrativo)',19,bold=True)
yt=y0+34
G=[('Estratégicos','Fijar políticas y prioridades del cantón · Planificar el desarrollo (plan de desarrollo, plan anual operativo) · Formular y aprobar el presupuesto con el plan · Dirigir y coordinar · Rendir cuentas',(AZm,AZ)),
   ('Sustantivos u operativos','Prestar servicios (residuos, aseo de vías, parques) · Resolver solicitudes (licencias, permisos) · Mantener la red vial cantonal · Proteger el ambiente · Atender otras necesidades según las competencias',(AZt,AZ)),
   ('De apoyo','Gestionar el talento humano · Contratar bienes, obras y servicios · Ejecutar y controlar el presupuesto · Gestionar tecnologías de información · Gestionar documentos · Administrar bienes municipales',(GRt,GR)),
   ('Evaluación y mejora','Medir resultados y desempeño · Valorar riesgos y verificar controles · Atender quejas y sugerencias · Proponer mejoras y darles seguimiento',(VEt,VE))]
xb=205; wb=790; hb=86; gap=40; ys=[]; yy=yt
for t,b,(f,c) in G:
    box(s,xb,yy,170,hb,t,None,fill=f,stroke=c,tcol=c,tfs=17,r=10,sw=3)
    box(s,xb+180,yy,wb-180,hb,None,b,fill=f,stroke=c,bfs=14,r=10,sw=2)
    ys.append(yy); yy+=hb+gap
yend=ys[-1]+hb
box(s,20,yt,165,yend-yt,'Personas y colectividad','al inicio: necesidades, derechos, intereses, solicitudes, expectativas y problemas',fill=TEt,stroke=TE,tcol=TE,tfs=17,bfs=14,r=12,sw=3)
box(s,1015,yt,165,yend-yt,'Personas y colectividad','en la finalidad: servicios recibidos, derechos protegidos, bienestar, interés público y contribución al valor público (Ley 10159, art. 5, inciso w)',fill=TEt,stroke=TE,tcol=TE,tfs=17,bfs=14,r=12,sw=3)
flecha(s,f'M 186 {ys[0]+hb/2} L 202 {ys[0]+hb/2}'); flecha(s,f'M 186 {ys[1]+hb/2} L 202 {ys[1]+hb/2}')
flecha(s,f'M 996 {ys[1]+hb/2} L 1012 {ys[1]+hb/2}')
flecha(s,f'M 420 {ys[0]+hb+2} L 420 {ys[1]-4}',col=AZ); tag(s,432,ys[0]+hb+26,'orientan: planes, prioridades y presupuesto',14,col=AZ,anchor='start')
flecha(s,f'M 860 {ys[2]-2} L 860 {ys[1]+hb+4}',col=VE); tag(s,848,ys[1]+hb+26,'proveen recursos',14,col=VE,anchor='end')
flecha(s,f'M 940 {ys[2]-2} L 940 {ys[1]+hb+28} L 1006 {ys[1]+hb+28} L 1006 {ys[0]+hb-14} L 998 {ys[0]+hb-14}',col=VE,sw=2)
flecha(s,f'M 420 {ys[2]+hb+2} L 420 {ys[3]-4}',col=OR,dash='8,6'); tag(s,432,ys[2]+hb+26,'datos de desempeño de todos los procesos',14,col=OR,anchor='start')
flecha(s,f'M 205 {ys[3]+hb/2} L 194 {ys[3]+hb/2} L 194 {ys[0]-12} L 300 {ys[0]-12} L 300 {ys[0]-2}',col=OR,dash='8,6',sw=2.5)
tag(s,312,ys[0]-14,'información para decidir, corregir y mejorar',14,col=OR,anchor='start')
flecha(s,f'M 1097 {yend+2} L 1097 {yend+20} L 900 {yend+20} L 900 {ys[3]+hb+2}',col=OR,dash='8,6',sw=2)
tag(s,1000,yend+40,'quejas y opinión de las personas usuarias',14,col=OR)
ya=yend+56
box(s,205,ya,790,80,'Auditoría interna','fiscaliza con independencia funcional y de criterio (Ley 8292, art. 25); no forma parte de los procesos que audita',fill=VIt,stroke=VI,tcol=VI,tfs=16,bfs=14,r=10,sw=2,dash='3,4')
# criterios de evaluación
yc=ya+102
crit=('Legalidad (CP, art. 11; LGAP, art. 11) · Calidad técnica (LGAP, art. 16) · Continuidad, eficiencia, adaptación e igualdad (LGAP, art. 4) · '
      'Accesibilidad (Ley 7600, art. 4) · Oportunidad: plazos legales y de entrega (Ley 10159, art. 29) · Eficacia y economía (Ley 8422, art. 3) · '
      'Satisfacción de las personas usuarias, cuando corresponda. La satisfacción mide la calidad del servicio y no sustituye la legalidad: una denegatoria motivada puede ser una salida conforme.')
box(s,20,yc,W-40,128,'Con qué se evalúa un proceso municipal',crit,fill=VEt,stroke=VE,tcol=VE,tfs=16,bfs=13,r=10,sw=2)
yl=yc+152
leyenda(s,yl)
yn2=yl+30
for i,l in enumerate(['Clasificación ilustrativa: cada municipalidad la adapta a sus competencias, servicios y estructura. Los procesos se nombran con verbos en infinitivo.',
                       'El Concejo Municipal, la Alcaldía y las oficinas intervienen en los procesos según sus competencias (CM, arts. 13 y 17); no son procesos.']):
    tag(s,W/2,yn2+i*20,l,14)
yf=yn2+50
for i,l in enumerate(['Fuentes: Bravo Carrasco (2009, p. 32); Beltrán Sanz et al. (2002, p. 22); Función Pública (2020, p. 59); CP, arts. 9, 11, 50, 51, 56, 169-175, 191 y 192;',
                       'LGAP, arts. 4, 9-11, 16, 113 y 114; Ley 8422, art. 3; Ley 10159, arts. 1, 4, 5, 13, 27-29, 31 y 33; Ley 2166, arts. 47-48; CM, arts. 13, 17, 156 y 157;',
                       'Ley 8292, art. 25; Ley 7600, art. 4.']):
    text(s,W/2,yf+i*19,l,13,italic=True,fill=INK2)
s.h=int(yf+50); s.save(D+'c4_proceso_b.svg'); print('B',s.h)
