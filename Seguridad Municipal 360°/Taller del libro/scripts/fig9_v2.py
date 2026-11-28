"""Figura 9 (v2, 28-11-2026): agrega la capacidad de actuación del responsable, la ficha del proceso,
indicadores comparables en el tiempo y la nota del cuarto grupo (evaluación). Misma anchura y estilo."""
import sys, subprocess; sys.path.insert(0,'/home/claude/figuras')
from svglib import *
exec(open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read().split('# ===== A.')[0].split('# =====')[0]) if False else None
src=open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read()
pre=src.split('# =====')[0]   # imports, colores y helpers
exec(pre)
s=SVG(W,1375)
text(s,W/2,40,'Un proceso',28,bold=True)
box(s,40,70,600,125,'Responsable: el superior','define procesos, proyectos, servicios y productos (Ley 10159, art. 28) y necesita capacidad de actuación (Beltrán Sanz et al., 2002, p. 30)',fill=AZt,stroke=AZ,tcol=AZ,tfs=23,bfs=18)
s.add(f'<circle cx="900" cy="125" r="95" fill="{VEt}" stroke="{VE}" stroke-width="3"/>')
text(s,900,92,'Ciclo de',19,bold=True); text(s,900,116,'Deming',19,bold=True)
text(s,900,146,'planear, hacer,',16,fill=INK2); text(s,900,166,'verificar,',16,fill=INK2); text(s,900,186,'actuar',16,fill=INK2)
arrow(s,440,195,440,226)
xs=[40,320,600,880]; ws=[240,240,240,280]
lab=[('Entradas',None,(GRt,GR)),('Actividades','secuencia ordenada y repetitiva',(AZt,AZ)),('Servicio','la prestación que ejecuta la dependencia',(AZm,AZ)),('Producto','lo que recibe la persona del cantón',(TEt,TE))]
for k,(t,b,f) in enumerate(lab):
    box(s,xs[k],230,ws[k],130,t,b,fill=f[0],stroke=f[1],tcol=f[1],tfs=24,bfs=19,sw=4 if k==3 else 3)
    if k<3: arrow(s,xs[k]+ws[k]+2,295,xs[k+1]-4,295)
path(s,'M 1020 360 L 1020 410 L 440 410 L 440 365',dash='9,6')
text(s,1150,445,'quien lo recibe juzga su validez (Medina León et al., 2009, p. 68)',19,anchor='end',italic=True,fill=INK2)
box(s,40,475,545,115,None,'Indicadores que muestren su evolución (Medina León et al., 2009, p. 68) y que puedan compararse en el tiempo (Beltrán Sanz et al., 2002, p. 35)',dash='9,6',bfs=18,fill=VEt,stroke=VE)
box(s,615,475,545,115,None,'Ficha de cada proceso: objetivo, entradas, salidas, responsable e indicadores (Zaratiegui, 1999, p. 85)',dash='9,6',bfs=18,fill=VEt,stroke=VE)
s.add('<line x1="40" y1="620" x2="1160" y2="620" stroke="#1E2A38" stroke-width="2"/>')
text(s,W/2,668,'El mapa de procesos de una municipalidad',28,bold=True)
bands=[('Estratégicos','Concejo y Alcaldía: definen y controlan metas, políticas y estrategias (plan de desarrollo y plan anual operativo, CM, art. 13).',(AZm,AZ)),
       ('Operativos','Los servicios que presta cada dependencia y los productos que recibe la persona: la calle limpia, la acera construida, el permiso otorgado, la consulta resuelta.',(AZt,AZ)),
       ('De apoyo','La administración que los sostiene: presupuesto, proveeduría, recursos humanos, sistemas.',(GRt,GR))]
y=705
for t,b,f in bands:
    box(s,40,y,240,160,t,None,fill=f[0],stroke=f[1],tcol=f[1],tfs=25)
    box(s,290,y,700,160,None,b,fill=f[0],stroke=f[1],bfs=21)
    y+=190
box(s,1010,895,150,160,'Persona','del cantón',fill=TEt,stroke=TE,tcol=TE,tfs=22,bfs=19,sw=4)
arrow(s,992,975,1006,975)
arrow(s,640,865,640,891); arrow(s,640,1085,640,1059)
text(s,W/2,1290,'Algunas guías públicas separan un cuarto grupo: los procesos de evaluación (Función Pública, 2020, p. 59).',18,italic=True,fill=INK2)
text(s,W/2,1330,'Fuentes: Zaratiegui (1999, pp. 82-85); Medina León et al. (2009, pp. 67-70);',18,italic=True,fill=INK2)
text(s,W/2,1356,'Beltrán Sanz et al. (2002, pp. 30, 35); Función Pública (2020, p. 59).',18,italic=True,fill=INK2)
s.save(D+'c4_proceso.svg')
print('svg')
