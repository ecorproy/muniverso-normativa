"""Figura 9 (v3, 29-11-2026). Rehecha a partir de la revisión técnica de ingeniería industrial y de las fuentes
del capítulo 4: la persona aparece al inicio y al final; salidas = bienes o servicios (no etapas sucesivas);
el dueño del proceso se distingue del superior de cada dependencia; Deming rodea todo el proceso;
producto, resultado e impacto; evaluación con varios criterios; el mapa usa procesos, no órganos ni oficinas,
e incluye evaluación y mejora."""
import sys; sys.path.insert(0,'/home/claude/figuras')
from svglib import *
src=open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read()
exec(src.split('# =====')[0])
s=SVG(W,1476)
text(s,W/2,40,'Un proceso',28,bold=True)
box(s,40,62,520,112,'Superior de cada dependencia','define los procesos de su dependencia (Ley 10159, art. 28): es una atribución jurídica',fill=GRt,stroke=GR,tcol=INK,tfs=22,bfs=17)
box(s,640,62,520,112,'Dueño del proceso','vela por el resultado de principio a fin, con autoridad y capacidad de actuación (Bravo Carrasco, 2009, p. 30; Beltrán Sanz et al., 2002, p. 30)',fill=AZt,stroke=AZ,tcol=AZ,tfs=22,bfs=17)
text(s,600,124,'pueden',15,italic=True,fill=INK2); text(s,600,142,'coincidir',15,italic=True,fill=INK2)
arrow(s,300,176,300,203); arrow(s,900,176,900,203)
# recinto del ciclo de Deming
s.add(f'<rect x="222" y="207" width="736" height="250" rx="18" fill="none" stroke="{VE}" stroke-width="3" stroke-dasharray="10,7"/>')
xs=[40,240,440,745,965]; ws=[175,175,280,195,195]
lab=[('Persona','necesidades y derechos; la norma que obliga a actuar',(TEt,TE)),
     ('Entradas','solicitudes, información y recursos de proveedores',(GRt,GR)),
     ('Proceso','actividades interrelacionadas, con decisiones, controles y rutas alternativas',(AZt,AZ)),
     ('Salidas','bienes (la acera construida) o servicios (la basura recogida)',(AZm,AZ)),
     ('Persona','recibe la salida: lo que este libro llama producto',(TEt,TE))]
for k,(t,b,f) in enumerate(lab):
    box(s,xs[k],222,ws[k],178,t,b,fill=f[0],stroke=f[1],tcol=f[1],tfs=23,bfs=16,sw=4 if k in (0,4) else 3)
    if k<4: arrow(s,xs[k]+ws[k]+2,311,xs[k+1]-4,311)
text(s,590,433,'Ciclo de Deming sobre todo el proceso: planear, hacer, verificar, actuar',17,italic=True,fill=VE)
# producto, resultado, impacto
niv=[('Producto','lo que la persona recibe'),('Resultado','que el servicio llegue completo a quienes lo necesitan'),('Impacto','que el cantón esté mejor')]
x=40
for k,(t,b) in enumerate(niv):
    box(s,x,478,350,92,t,b,fill='white',stroke=TE,tcol=TE,tfs=21,bfs=17)
    if k<2: arrow(s,x+352,524,x+381,524)
    x+=385
box(s,40,592,545,150,'Se evalúa por','legalidad (LGAP, art. 11), eficacia y eficiencia (Ley 10159, art. 1), oportunidad y satisfacción de quien lo recibe',fill=VEt,stroke=VE,tcol=VE,tfs=21,bfs=17,dash='9,6')
box(s,615,592,545,150,'Ficha e indicadores','objetivo, entradas, salidas, responsable e indicadores (Zaratiegui, 1999, p. 85); indicadores con forma de cálculo, periodicidad y resultado esperado, comparables en el tiempo (Beltrán Sanz et al., 2002, pp. 35, 38)',fill=VEt,stroke=VE,tcol=VE,tfs=21,bfs=16,dash='9,6')
s.add('<line x1="40" y1="768" x2="1160" y2="768" stroke="#1E2A38" stroke-width="2"/>')
text(s,W/2,810,'Un mapa de procesos municipal (ejemplo)',28,bold=True)
# bandas de entrada y salida
box(s,40,836,130,520,'Personas','necesidades y derechos; la ley y el plan',fill=TEt,stroke=TE,tcol=TE,tfs=20,bfs=16,sw=4)
box(s,1030,836,130,520,'Personas','reciben bienes y servicios',fill=TEt,stroke=TE,tcol=TE,tfs=20,bfs=16,sw=4)
G=[('Estratégicos','Planificar el desarrollo del cantón (CM, art. 13) · Dirigir y controlar la gestión · Gestionar el riesgo · Rendir cuentas (CM, art. 17)',(AZm,AZ),120),
   ('Operativos','Gestionar la red vial cantonal · Recolectar los residuos · Otorgar permisos de construcción · Atender consultas y trámites · Mantener parques y espacios públicos',(AZt,AZ),130),
   ('De apoyo','Contratar bienes y servicios · Gestionar el presupuesto · Gestionar el talento humano · Gestionar las tecnologías de información · Gestionar los documentos',(GRt,GR),120),
   ('Evaluación y mejora','Medir y dar seguimiento · Controlar internamente · Auditar · Atender quejas y sugerencias · Realimentar la planificación',(VEt,VE),110)]
y=836
for t,b,f,h in G:
    box(s,190,y,190,h,t,None,fill=f[0],stroke=f[1],tcol=f[1],tfs=19)
    box(s,390,y,600,h,None,b,fill=f[0],stroke=f[1],bfs=17)
    y+=h+16
arrow(s,172,1031,186,1031); arrow(s,992,1031,1026,1031)
path(s,'M 1010 1326 L 1010 896 L 996 896',dash='8,6')
text(s,W/2,1388,'El Concejo y la Alcaldía no son procesos: deciden en ellos según sus competencias. Las oficinas tampoco: una misma oficina',16,italic=True,fill=INK2)
text(s,W/2,1410,'participa en varios procesos. Los procesos concretos varían en cada municipalidad.',16,italic=True,fill=INK2)
text(s,W/2,1440,'Fuentes: Zaratiegui (1999, p. 85); Medina León et al. (2009, pp. 68-70); Beltrán Sanz et al. (2002, pp. 30, 35, 38); Bravo Carrasco (2009,',15,italic=True,fill=INK2)
text(s,W/2,1460,'pp. 27-32); Mallar (2010); Función Pública (2020, pp. 46-47, 59); CM, arts. 13 y 17; LGAP, art. 11; Ley 10159, arts. 1 y 28.',15,italic=True,fill=INK2)
s.h=1476
s.save(D+'c4_proceso.svg'); print('svg')
