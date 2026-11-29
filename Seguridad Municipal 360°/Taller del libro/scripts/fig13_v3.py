"""Figura 13 (v3, 29-11-2026). De la actividad municipal a los productos, servicios y resultados.
Proceso y proyecto no excluyentes; salidas intermedias y finales de varias clases; momentos de una salida;
destinatario inmediato y beneficiario final; cadena de resultados con factores externos y valor público
(Ley 10159, art. 5, inciso w); tres niveles de medición; ciclo legal de asignación, registro y evaluación."""
import sys; sys.path.insert(0,'/home/claude/figuras')
from svglib import *
src=open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read()
exec(src.split('# =====')[0])
exec(open('/home/claude/adenda_scripts/fig9_v4.py').read().split("s=SVG(W,1800)")[0].split("exec(src.split('# =====')[0])")[1])
s=SVG(W,1800)
text(s,W/2,36,'De la actividad municipal a los productos, servicios y resultados',25,bold=True)
# 1. organización del trabajo
y1=60
box(s,20,y1,230,214,'Actividades y tareas','lo que hacen las personas; la actividad no tiene objetivo por sí misma, pero puede producir una salida intermedia (Bravo Carrasco, 2009, pp. 28-29)',fill=GRt,stroke=GR,tcol=INK,tfs=17,bfs=13,r=12,sw=2)
box(s,290,y1,330,96,'Proceso','actividades interrelacionadas y repetitivas que generan salidas previstas',fill=AZt,stroke=AZ,tcol=AZ,tfs=18,bfs=13,r=12,sw=3)
box(s,290,y1+118,330,96,'Proyecto','esfuerzo temporal organizado para alcanzar objetivos y resultados específicos, con plazo',fill=AZt,stroke=AZ,tcol=AZ,tfs=18,bfs=13,r=12,sw=3)
flecha(s,f'M 251 {y1+48} L 286 {y1+48}'); flecha(s,f'M 251 {y1+166} L 286 {y1+166}')
# relación proceso-proyecto
flecha(s,f'M 380 {y1+98} L 380 {y1+115}',col=VE,sw=2); flecha(s,f'M 530 {y1+116} L 530 {y1+99}',col=VE,sw=2)
text(s,455,y1+112,'no se excluyen',12,italic=True,fill=VE)
box(s,640,y1,540,214,None,None,fill=AZm,stroke=AZ,r=12,sw=3)
text(s,910,y1+30,'Salidas verificables',18,bold=True,fill=AZ)
text(s,910,y1+54,'intermedias (van a otro proceso u oficina) o finales (salen de la institución)',13,width=510,fill=INK)
cl=[('Bienes','la acera construida'),('Servicios','la recolección de residuos'),('Información y documentos','un informe técnico'),('Decisiones administrativas','una licencia otorgada o denegada')]
for k,(a,b) in enumerate(cl):
    x=652+k*132
    box(s,x,y1+100,124,100,a,b,fill='white',stroke=AZ,tcol=AZ,tfs=13,bfs=12,r=8,sw=1.5)
flecha(s,f'M 621 {y1+48} L 637 {y1+48}'); flecha(s,f'M 621 {y1+166} L 637 {y1+166}')
text(s,W/2,y1+244,'Un proyecto puede servirse de los procesos de la institución y crear, modificar o mejorar procesos. Ambos generan salidas.',14,italic=True,fill=INK2)
text(s,W/2,y1+264,'El servicio no es una etapa previa al producto: bienes y servicios son clases de salida (Mallar, 2010, sección Elementos del proceso).',14,italic=True,fill=INK2)
# 2. momentos de una salida
y2=y1+296
text(s,W/2,y2,'Los momentos de una salida',19,bold=True)
mom=[('Se genera',''),('Es conforme','cumple requisitos legales y técnicos'),('Se entrega o presta','al destinatario inmediato'),('Se usa',''),('Produce efectos','')]
mw=212; x=20
for k,(a,b) in enumerate(mom):
    box(s,x,y2+16,mw,70,a,b or None,fill=AZt if k<3 else TEt,stroke=AZ if k<3 else TE,tcol=AZ if k<3 else TE,tfs=16,bfs=13,r=10,sw=2)
    if k<4: flecha(s,f'M {x+mw+1} {y2+51} L {x+mw+17} {y2+51}')
    x+=mw+20
# 3. destinatarios
y3=y2+112
box(s,20,y3,540,92,'Destinatario inmediato','quien recibe la salida: otro proceso, otra oficina o la persona solicitante. Puede ser interno o externo.',fill=TEt,stroke=TE,tcol=TE,tfs=17,bfs=14,r=12,sw=2)
box(s,640,y3,540,92,'Beneficiario final','la persona y la colectividad del cantón: la razón última de la gestión municipal, aunque no reciba cada salida intermedia',fill=TEt,stroke=TE,tcol=TE,tfs=17,bfs=14,r=12,sw=3)
flecha(s,f'M 562 {y3+46} L 636 {y3+46}',col=TE)
text(s,600,y3+38,'al final',12,italic=True,fill=TE)
# 4. cadena de resultados
y4=y3+122
text(s,W/2,y4,'De lo entregado al valor público',19,bold=True)
rc=[('Productos y servicios entregados','cobertura y cantidad',AZt,AZ),('Resultados','cambios en la situación de las personas',TEt,TE),('Impactos','efectos más amplios y duraderos en el cantón',TEt,TE),('Contribución al valor público','"capacidad de la Administración Pública para dar respuesta a problemas relevantes de la población" (Ley 10159, art. 5, inciso w)',VEt,VE)]
ws=[240,240,240,380]; x=20
xs=[]
for k,(a,b,f,c) in enumerate(rc):
    box(s,x,y4+16,ws[k],118,a,b,fill=f,stroke=c,tcol=c,tfs=16,bfs=13,r=12,sw=2)
    xs.append(x)
    if k<3:
        flecha(s,f'M {x+ws[k]+1} {y4+75} L {x+ws[k]+19} {y4+75}')
    x+=ws[k]+20
box(s,270,y4+160,860,56,None,'Factores externos y otros actores: otras instituciones, la economía, el clima, la conducta de la propia población',fill='white',stroke=AM,bfs=13,r=10,sw=2,dash='5,4')
for xx in (xs[1]+125,xs[2]+125,xs[3]+120):
    flecha(s,f'M {xx} {y4+158} L {xx} {y4+138}',col=AM,sw=2,dash='5,4')
text(s,W/2,y4+238,'En esta fila, cada flecha significa «contribuye a», no «causa». Ninguna salida genera por sí sola valor público; más productos no son más resultados, ni la cobertura es impacto.',14,italic=True,fill=INK2)
# 5. niveles de medición
y5=y4+268
text(s,W/2,y5,'Tres niveles de medición: se relacionan, no se confunden',19,bold=True)
nv=[('Desempeño individual','metas cuantitativas de productos y servicios asignados a la persona servidora, con plazos de entrega y tiempos estimados (Ley 2166, arts. 47-48; Ley 10159, arts. 28-29)',GRt,GR),
    ('Desempeño del proceso','calidad, tiempos, cumplimiento, capacidad, eficacia y eficiencia del proceso; lo comparten varias personas y oficinas',AZt,AZ),
    ('Desempeño institucional','objetivos, planes y políticas cumplidos, resultados y contribución al valor público; influyen factores externos',VEt,VE)]
for k,(a,b,f,c) in enumerate(nv):
    box(s,20+k*393,y5+16,374,126,a,b,fill=f,stroke=c,tcol=c if c!=GR else INK,tfs=16,bfs=13,r=12,sw=2)
# 6. ciclo legal
y6=y5+172
text(s,W/2,y6,'El ciclo que fija la ley para el trabajo individual',19,bold=True)
cy=[('Definir el trabajo','el superior define procesos, proyectos, productos y servicios'),
    ('Asignar','la jefatura, al inicio del año: metas, plazos de entrega y tiempo estimado'),
    ('Registrar','cada persona servidora, a diario, en el sistema informático'),
    ('Dar seguimiento','la jefatura, al plan de trabajo anual'),
    ('Evaluar','con indicadores y evidencias de las salidas asignadas'),
    ('Mejorar','la evaluación es un mecanismo de mejora continua')]
cw=178; x=20
for k,(a,b) in enumerate(cy):
    box(s,x,y6+16,cw,112,a,b,fill=AZt if k<5 else 'white',stroke=AZ if k<5 else OR,tcol=AZ if k<5 else OR,tfs=15,bfs=12,r=10,sw=2,dash=None if k<5 else '7,5')
    if k<5: flecha(s,f'M {x+cw+1} {y6+72} L {x+cw+17} {y6+72}')
    x+=cw+18
flecha(s,f'M {20+5*196+cw/2} {y6+130} L {20+5*196+cw/2} {y6+150} L {20+cw/2} {y6+150} L {20+cw/2} {y6+132}',col=OR,dash='8,6',sw=2.5)
text(s,W/2,y6+170,'Ley 2166, arts. 47-48; Ley 10159, arts. 27-29. El registro diario se vincula a procesos, proyectos y productos; registrar una actividad no acredita una meta.',13,italic=True,fill=INK2)
text(s,W/2,y6+190,'Un incumplimiento por falta de recursos, actos de terceros o fallas del proceso no se imputa sin más a la persona, y una evaluación',13,italic=True,fill=INK2)
text(s,W/2,y6+208,'desfavorable no es por sí misma responsabilidad disciplinaria (Ley 10159, art. 21; LGAP, art. 211).',13,italic=True,fill=INK2)
yf=y6+236
text(s,W/2,yf,'Fuentes: Bravo Carrasco (2009, pp. 27-30); Beltrán Sanz et al. (2002, pp. 30-31, 34, 38); Mallar (2010); Ley 2166, arts. 47-48; Ley 10159, arts. 5, inciso w, 21 y 27-29; LGAP, art. 211.',12.5,italic=True,fill=INK2)
s.h=int(yf+22)
s.save(D+'c4_contraste.svg'); print('svg',s.h)
