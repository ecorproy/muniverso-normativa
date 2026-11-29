"""Figura 9 (v4, 29-11-2026). Revisión con el protocolo de revisión jurídica, técnica y gráfica:
panel A, anatomía técnica de un proceso (proveedores, entradas, proceso, salidas, destinatarios;
objetivo, alcance, requisitos, riesgos y controles; recursos distintos de las entradas; indicadores,
retroalimentación y PHVA; superior jerárquico y responsable del proceso); panel B, sistema de procesos
de una municipalidad con cuatro grupos, auditoría interna independiente y flechas con significado."""
import sys; sys.path.insert(0,'/home/claude/figuras')
from svglib import *
src=open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read()
exec(src.split('# =====')[0])
OR='#B07A12'   # retroalimentación (ámbar de la paleta)
MK={}
def _mk(s,col):
    if col in MK: return MK[col]
    i=f'm{len(MK)}'; MK[col]=i
    s.add(f'<defs><marker id="{i}" markerWidth="13" markerHeight="13" refX="10" refY="6.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L13,6.5 L0,13 Z" fill="{col}"/></marker></defs>')
    return i
def flecha(s,d,col=INK,sw=3,dash=None):
    m=_mk(s,col); da=f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" marker-end="url(#{m})"{da}/>')
def tag(s,x,y,t,fs=14,col=INK2,anchor='middle',bold=False):
    text(s,x,y,t,fs,anchor=anchor,italic=not bold,bold=bold,fill=col)

s=SVG(W,1800)
# ------------------------------------------------------------------ PANEL A
text(s,W/2,36,'A. Anatomía técnica de un proceso',26,bold=True)
# banda de dirección y control (arriba)
ctl=[('Objetivo y alcance','para qué existe; primera y última actividad'),
     ('Requisitos legales y técnicos','Constitución, leyes, reglamentos, acuerdos y normas técnicas adoptadas'),
     ('Riesgos y controles','valoración del riesgo y actividades de control (Ley 8292, arts. 14 y 18)')]
for k,(t,b) in enumerate(ctl):
    x=330+k*183
    box(s,x,52,177,118,t,b,fill=AZt,stroke=AZ,tcol=AZ,tfs=14,bfs=12.5,r=10,sw=2)
    flecha(s,f'M {x+88} 172 L {x+88} 196',col=AZ,sw=2.5)
# fila principal
yr=200; hr=216
cols=[(20,140,'Proveedores','internos: otros procesos y dependencias. Externos: personas solicitantes, instituciones, contratistas',GRt,GR),
      (180,135,'Entradas','lo que se trata o transforma: solicitudes, documentos, información del caso, materiales',GRt,GR),
      (330,540,None,None,AZt,AZ),
      (888,140,'Salidas','previstas, intermedias o finales: bienes, servicios, información, documentos, decisiones',AZm,AZ),
      (1046,134,'Destinatarios','internos: otro proceso u oficina. Externos: la persona y la colectividad',TEt,TE)]
for x,w,t,b,f,c in cols:
    if t: box(s,x,yr,w,hr,t,b,fill=f,stroke=c,tcol=c,tfs=17,bfs=14,r=12,sw=3)
box(s,330,yr,540,hr,None,None,fill=AZt,stroke=AZ,r=14,sw=3)
text(s,600,yr+30,'Proceso',22,bold=True,fill=AZ)
text(s,600,yr+54,'actividades interrelacionadas que usan o transforman las entradas para generar salidas previstas',14,width=500,fill=INK2)
# actividades internas, decisión, iteración
ay=yr+116
for i,(x,l) in enumerate([(350,'Actividad'),(478,'Actividad')]):
    box(s,x,ay-24,110,48,None,None,fill='white',stroke=AZ,r=8,sw=2); text(s,x+55,ay+5,l,14,fill=INK2)
diamond(s,668,ay,120,74,'¿Cumple?',fs=14,fill=AMt,stroke=AM)
box(s,752,ay-24,104,48,None,None,fill='white',stroke=AZ,r=8,sw=2); text(s,804,ay+5,'Actividad',14,fill=INK2)
flecha(s,f'M 461 {ay} L 474 {ay}',sw=2); flecha(s,f'M 589 {ay} L 606 {ay}',sw=2)
flecha(s,f'M 729 {ay} L 748 {ay}',sw=2)
tag(s,738,ay-8,'sí',13)
flecha(s,f'M 668 {ay+38} L 668 {ay+62} L 533 {ay+62} L 533 {ay+28}',sw=2,dash='5,4')
tag(s,600,ay+80,'no: corregir o pedir más información (iteración)',13)
# flechas de flujo
for x1,x2 in [(161,177),(316,327),(871,885),(1029,1043)]:
    flecha(s,f'M {x1} {yr+hr/2} L {x2} {yr+hr/2}')
flecha(s,f'M 856 {ay} L 868 {ay}',sw=2)
# recursos (abajo)
yrec=yr+hr+28
box(s,330,yrec,540,90,'Recursos que ejecutan el proceso','personas · materiales e infraestructura · tecnologías y sistemas · información de apoyo. No son lo que se transforma.',fill=VEt,stroke=VE,tcol=VE,tfs=16,bfs=14,r=10,sw=2)
for x in (420,600,780): flecha(s,f'M {x} {yrec-2} L {x} {yr+hr+4}',col=VE,sw=2.5)
# indicadores y PHVA
box(s,888,yrec,292,90,'Indicadores','de entrada, de proceso y de salida: tiempo, cumplimiento, capacidad, conformidad',fill='white',stroke=VE,tcol=VE,tfs=16,bfs=13,r=10,sw=2,dash='7,5')
box(s,20,yrec,290,90,'Mejora continua (PHVA)','planificar, hacer, verificar, actuar: corregir, prevenir, ajustar y mejorar',fill='white',stroke=OR,tcol=OR,tfs=16,bfs=13,r=10,sw=2,dash='7,5')
# retroalimentación: destinatarios -> indicadores -> PHVA -> proceso
flecha(s,f'M 1115 {yr+hr+2} L 1115 {yrec-4}',col=OR,sw=2.5,dash='8,6')
flecha(s,f'M 1034 {yrec+90+4} L 1034 {yrec+110} L 165 {yrec+110} L 165 {yrec+94}',col=OR,sw=2.5,dash='8,6')
tag(s,600,yrec+128,'retroalimentación: lo que se mide vuelve a la gestión del proceso',14,col=OR)
flecha(s,f'M 290 {yrec-2} L 290 {yr+hr+16} L 350 {yr+hr+16} L 350 {yr+hr+4}',col=OR,sw=2.5,dash='8,6')
# responsabilidades
yres=yrec+146
box(s,20,yres,400,124,'Superior jerárquico','atribución jurídica: define los procesos, proyectos, productos y servicios de su dependencia (Ley 2166, art. 47; Ley 10159, art. 28)',fill=GRt,stroke=GR,tcol=INK,tfs=17,bfs=14,r=10,sw=2)
box(s,780,yres,400,124,'Responsable o dueño del proceso','figura de gestión: coordina, da seguimiento y promueve la mejora, con las atribuciones que la institución le confiera (Bravo Carrasco, 2009, p. 30; Beltrán Sanz et al., 2002, p. 30)',fill=AZt,stroke=AZ,tcol=AZ,tfs=17,bfs=14,r=10,sw=2)
box(s,432,yres,336,124,None,'Pueden coincidir o no: depende de la estructura, las competencias, el alcance del proceso y la designación. Si el proceso cruza varias dependencias, se coordina sin cambiar la jerarquía (CM, art. 17, inciso a).',fill='white',stroke=GR,bfs=13,r=10,sw=1.5,dash='5,4')
# leyenda
yl=yres+150
def ley(x,col,dash,t):
    flecha(s,f'M {x} {yl} L {x+46} {yl}',col=col,sw=2.5,dash=dash); text(s,x+54,yl+5,t,14,anchor='start',fill=INK2)
ley(20,INK,None,'flujo de trabajo'); ley(220,AZ,None,'dirección, requisitos y control'); ley(530,VE,None,'recursos y apoyo'); ley(770,OR,'8,6','retroalimentación y mejora')
tag(s,W/2,yl+30,'Representación conceptual de alto nivel: no describe un procedimiento operativo.',14)
yA=yl+52
s.add(f'<line x1="20" y1="{yA}" x2="{W-20}" y2="{yA}" stroke="{INK}" stroke-width="2"/>')
# ------------------------------------------------------------------ PANEL B
y0=yA+36
text(s,W/2,y0,'B. Sistema de procesos de una municipalidad (ejemplo ilustrativo)',26,bold=True)
yt=y0+44
G=[('Estratégicos','Fijar políticas y prioridades del cantón · Planificar el desarrollo (plan de desarrollo, plan anual operativo) · Formular y aprobar el presupuesto con el plan · Dirigir y coordinar · Rendir cuentas',(AZm,AZ)),
   ('Sustantivos u operativos','Prestar servicios (residuos, aseo de vías, parques) · Resolver solicitudes (licencias, permisos) · Mantener la red vial cantonal · Proteger el ambiente · Atender otras necesidades según las competencias',(AZt,AZ)),
   ('De apoyo','Gestionar el talento humano · Contratar bienes, obras y servicios · Ejecutar y controlar el presupuesto · Gestionar tecnologías de información · Gestionar documentos · Administrar bienes municipales',(GRt,GR)),
   ('Evaluación y mejora','Medir resultados y desempeño · Valorar riesgos y verificar controles · Atender quejas y sugerencias · Proponer mejoras y darles seguimiento',(VEt,VE))]
xb=205; wb=790; hb=86; gap=40
ys=[]
y=yt
for t,b,(f,c) in G:
    box(s,xb,y,170,hb,t,None,fill=f,stroke=c,tcol=c,tfs=17,r=10,sw=3)
    box(s,xb+180,y,wb-180,hb,None,b,fill=f,stroke=c,bfs=14,r=10,sw=2)
    ys.append(y); y+=hb+gap
yend=ys[-1]+hb
# personas a ambos lados
box(s,20,yt,165,yend-yt,'Personas y colectividad','al inicio: necesidades, derechos, intereses, solicitudes, expectativas y problemas',fill=TEt,stroke=TE,tcol=TE,tfs=17,bfs=14,r=12,sw=3)
box(s,1015,yt,165,yend-yt,'Personas y colectividad','en la finalidad: servicios recibidos, derechos protegidos, bienestar, interés público y contribución al valor público (Ley 10159, art. 5, inciso w)',fill=TEt,stroke=TE,tcol=TE,tfs=17,bfs=14,r=12,sw=3)
# entradas desde personas
flecha(s,f'M 186 {ys[0]+hb/2} L 202 {ys[0]+hb/2}'); flecha(s,f'M 186 {ys[1]+hb/2} L 202 {ys[1]+hb/2}')
# salidas hacia personas
flecha(s,f'M 996 {ys[1]+hb/2} L 1012 {ys[1]+hb/2}')
# estratégicos orientan
flecha(s,f'M 420 {ys[0]+hb+2} L 420 {ys[1]-4}',col=AZ); tag(s,432,ys[0]+hb+29,'orientan: planes, prioridades y presupuesto',14,col=AZ,anchor='start')
# apoyo provee
flecha(s,f'M 860 {ys[2]-2} L 860 {ys[1]+hb+4}',col=VE); tag(s,848,ys[1]+hb+29,'proveen recursos',14,col=VE,anchor='end')
flecha(s,f'M 940 {ys[2]-2} L 940 {ys[1]+hb+30} L 1006 {ys[1]+hb+30} L 1006 {ys[0]+hb-14} L 998 {ys[0]+hb-14}',col=VE,sw=2)
# datos hacia evaluación
flecha(s,f'M 420 {ys[2]+hb+2} L 420 {ys[3]-4}',col=OR,dash='8,6'); tag(s,432,ys[2]+hb+29,'datos de desempeño de todos los procesos',14,col=OR,anchor='start')
# evaluación realimenta estratégicos
flecha(s,f'M 205 {ys[3]+hb/2} L 196 {ys[3]+hb/2} L 196 {ys[0]-10} L 300 {ys[0]-10} L 300 {ys[0]-2}',col=OR,dash='8,6',sw=2.5)
tag(s,312,ys[0]-14,'información para decidir, corregir y mejorar',14,col=OR,anchor='start')
# quejas desde personas
flecha(s,f'M 1097 {yend+2} L 1097 {yend+22} L 900 {yend+22} L 900 {ys[3]+hb+2}',col=OR,dash='8,6',sw=2)
tag(s,1000,yend+44,'quejas y opinión de las personas usuarias',14,col=OR)
# auditoría interna
ya=yend+56
box(s,205,ya,790,76,'Auditoría interna','fiscaliza con independencia funcional y de criterio (Ley 8292, art. 25); no forma parte de los procesos que audita',fill=VIt,stroke=VI,tcol=VI,tfs=16,bfs=14,r=10,sw=2,dash='3,4')
# notas
yn=ya+98
for i,l in enumerate(['Clasificación ilustrativa: cada municipalidad la adapta a sus competencias, servicios y estructura. Los procesos se nombran con verbos en infinitivo.',
                       'El Concejo Municipal, la Alcaldía y las oficinas intervienen en los procesos según sus competencias (CM, arts. 13 y 17); no son procesos.']):
    tag(s,W/2,yn+i*20,l,14)
yf=yn+52
for i,l in enumerate(['Fuentes: Bravo Carrasco (2009, pp. 27-32); Beltrán Sanz et al. (2002, pp. 14, 22, 30-31, 34-35, 46); Función Pública (2020, pp. 56, 59); Mallar (2010, sección Elementos',
                       'del proceso); Zaratiegui (1999, p. 85); CP, arts. 169 y 175; CM, arts. 13 y 17; Ley 8292, arts. 14, 18 y 25; Ley 2166, art. 47; Ley 10159, arts. 5, inciso w, y 28.']):
    text(s,W/2,yf+i*19,l,13,italic=True,fill=INK2)
s.h=int(yf+40)
s.save(D+'c4_proceso.svg'); print('svg',s.h)
