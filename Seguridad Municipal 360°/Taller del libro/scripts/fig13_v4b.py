"""Figura 13, panel B (29-11-2026): las obligaciones operativas de la Ley 2166 (arts. 47 y 48) y de la Ley 10159
(arts. 27, 28 y 29), una por una, por sujeto obligado y por momento del año, con su base en ambas leyes y su consecuencia."""
import sys; sys.path.insert(0,'/home/claude/figuras')
from svglib import *
src=open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read()
exec(src.split('# =====')[0])
exec(open('/home/claude/adenda_scripts/fig9_v4.py').read().split("s=SVG(W,1800)")[0].split("exec(src.split('# =====')[0])")[1])
s=SVG(W,1700)
text(s,W/2,32,'B. Las obligaciones de la ley: quién hace qué, cuándo y con qué consecuencia',22,bold=True)
text(s,W/2,56,'Ley 2166, arts. 47 y 48 (L2166) · Ley 10159, arts. 27, 28 y 29 (L10159)',15,italic=True,fill=INK2)
# columnas de tiempo
X0=200; CW=[318,318,318]; GX=14
cx=[X0, X0+CW[0]+GX, X0+CW[0]+CW[1]+2*GX]
T=['Al inicio del año','Durante el año, cada día','Durante el año y al cierre']
for i,t in enumerate(T):
    box(s,cx[i],72,CW[i],34,None,None,fill=INK,stroke=INK,r=6,sw=1); text(s,cx[i]+CW[i]/2,95,t,15,bold=True,fill='white')
# carriles
L=[('Superior de la dependencia',172,GRt,GR),
   ('Jefatura y superior jerárquico de cada persona',460,AZt,AZ),
   ('Cada persona servidora, incluido el nivel directivo',470,TEt,TE),
   ('Administración municipal',112,VEt,VE)]
y=116; LY={}
for k,(t,h,f,c) in enumerate(L):
    s.add(f'<rect x="20" y="{y}" width="{W-40}" height="{h}" fill="{f}" fill-opacity="0.35" stroke="{c}" stroke-width="1.5"/>')
    box(s,26,y+6,164,h-12,t,None,fill=f,stroke=c,tcol=c,tfs=15,r=8,sw=2)
    LY[k]=(y,h); y+=h+8
yfin=y
def ob(n,col,y,h,tit,body,base,grave=None,w=None,x=None,fill='white',stroke=AZ):
    x=x if x is not None else cx[col]; w=w or CW[col]
    box(s,x,y,w,h,None,None,fill=fill,stroke=stroke,r=10,sw=2.5)
    s.add(f'<circle cx="{x+22}" cy="{y+22}" r="15" fill="{stroke}"/>'); text(s,x+22,y+28,str(n),16,bold=True,fill='white')
    yy=y+28; yy+=text(s,x+44,yy,tit,15,anchor='start',bold=True,fill=stroke,width=w-54,lh=1.15)
    yy+=4; yy+=text(s,x+14,yy+10,body,12.5,anchor='start',fill=INK2,width=w-26,lh=1.22)
    text(s,x+14,y+h-(30 if grave else 12),base,12,anchor='start',italic=True,fill=INK,width=w-26)
    if grave:
        box(s,x+14,y+h-26,w-28,20,None,None,fill=ROt,stroke=RO,r=5,sw=1.2); text(s,x+w/2,y+h-11,grave,11.5,bold=True,fill=RO)
    return (x,y,w,h)
# 1 superior
y1=LY[0][0]+10
b1=ob(1,0,y1,152,'Definir procesos, proyectos, productos y servicios','de la dependencia, conforme a la normativa vigente y a los planes estratégicos institucionales','L2166, art. 47 · L10159, art. 28',stroke=INK)
bm=box(s,cx[2],y1,CW[2],152,'Lineamientos de Mideplán','para homogeneizar métodos de evaluación y sistemas de información, «con las salvedades respectivas» (L2166, art. 47; L10159, art. 28). En la municipalidad rige su autonomía.',fill='white',stroke=GR,tcol=INK,tfs=14,bfs=12,r=10,sw=1.5,dash='5,4')
# jefatura
yj=LY[1][0]+10
b2=ob(2,0,yj,138,'Distribuir a todo el personal','asignar y distribuir a todas las personas servidoras entre los procesos, proyectos, productos y servicios de la dependencia','L2166, art. 48 · L10159, art. 29')
b3=ob(3,0,yj+150,138,'Fijar metas individuales','de productos y servicios prestados, vinculadas a los procesos y proyectos de la dependencia','L2166, art. 47 · L10159, art. 28')
b4=ob(4,1,yj+150,138,'Indicadores, plazos y tiempos','indicadores cuantitativos de cumplimiento de metas; plazos de entrega y tiempo estimado de elaboración','L2166, arts. 47-48 · L10159, arts. 28-29')
b9=ob(9,2,yj,170,'Dar seguimiento al plan anual','cada superior jerárquico sigue el plan de trabajo anual con la información del sistema','L2166, art. 48 · L10159, art. 29','falta grave (L10159: previo procedimiento)')
b10=ob(10,2,yj+182,258,'Evaluar objetivamente','individual: metas de productos y servicios asignados. Niveles directivos: cumplimiento de metas y objetivos institucionales. Instrumento objetivo, sin injerencia política ni persecución; sirve a la mejora continua. Para la anualidad: 80 % metas y 20 % competencias (L2166, art. 48).','L10159, arts. 27-28 · L2166, art. 47')
# persona
yp=LY[2][0]+10
b5=ob(5,0,yp+40,150,'Ejecutar el trabajo asignado','los procesos, proyectos, productos y servicios asignados particularmente, en sus plazos y tiempos, con dedicación, intensidad y calidad','L10159, art. 29 · CM, art. 156, inciso b',stroke=TE)
b6=ob(6,1,yp,140,'Registrar a diario','las actividades vinculadas a los procesos, proyectos y productos, y el cumplimiento de plazos y tiempos','L2166, art. 48 · L10159, art. 29',stroke=TE)
b7=ob(7,1,yp+152,150,'Mantener al día la información','necesaria para evaluar su desempeño, según lo asignado, sus plazos y tiempos; incluido todo el nivel directivo','L2166, art. 48 · L10159, art. 29','falta grave si se incumple',stroke=TE)
b8=ob(8,1,yp+314,138,'Solo durante la jornada laboral','el sistema se alimenta exclusivamente durante la jornada de trabajo','L10159, art. 29 (no figura en L2166)',stroke=TE,fill=AMt)
# administración
ya=LY[3][0]+10
bs=box(s,cx[0],ya,CW[0]+CW[1]+GX,92,'Establecer y poner a disposición el sistema informático','para el seguimiento regular y frecuente del plan de trabajo (L2166, art. 48; L10159, art. 29)',fill='white',stroke=VE,tcol=VE,tfs=15,bfs=12.5,r=10,sw=2.5)
# flechas de flujo
def mid(b,side):
    x,y,w,h=b
    return {'b':(x+w/2,y+h),'t':(x+w/2,y),'r':(x+w,y+h/2),'l':(x,y+h/2)}[side]
(x1,y1_),(x2,y2_)=mid(b1,'b'),mid(b2,'t'); flecha(s,f'M {x1} {y1_+2} L {x2} {y2_-3}')
(x1,y1_),(x2,y2_)=mid(b2,'b'),mid(b3,'t'); flecha(s,f'M {x1} {y1_+2} L {x2} {y2_-3}')
(x1,y1_),(x2,y2_)=mid(b3,'r'),mid(b4,'l'); flecha(s,f'M {x1+2} {y1_} L {x2-3} {y2_}')
# 4 -> 5 (asignación llega a la persona)
x4,y4,w4,h4=b4; x5,y5,w5,h5=b5
x3,y3,w3,h3=b3
flecha(s,f'M {x3+w3/2} {y3+h3+2} L {x5+w5/2} {y5-3}')
tag(s,x3+w3/2+10,y3+h3+30,'cada persona recibe su asignación,',12,anchor='start')
tag(s,x3+w3/2+10,y3+h3+46,'con metas, plazos y tiempos (2, 3 y 4)',12,anchor='start')
# 5 -> 6, 6 -> 7, 8 condiciona 6
flecha(s,f'M {x5+w5+2} {y5+30} L {b6[0]-3} {y5+30}')
flecha(s,f'M {b6[0]+b6[2]/2} {b6[1]+b6[3]+2} L {b7[0]+b7[2]/2} {b7[1]-3}')
flecha(s,f'M {b8[0]+20} {b8[1]-2} L {b8[0]+20} {b7[1]+b7[3]+3}',col=AZ,sw=2)
# sistema apoya registro (verde)
flecha(s,f'M {cx[1]+CW[1]-40} {ya-2} L {cx[1]+CW[1]-40} {b8[1]+b8[3]+3}',col=VE)
tag(s,cx[2]+12,ya+40,'el sistema recibe el registro',12.5,col=VE,anchor='start'); tag(s,cx[2]+12,ya+58,'diario de cada persona (6 a 8)',12.5,col=VE,anchor='start')
# 7 -> 9 (información para el seguimiento)
x7,y7,w7,h7=b7; x9,y9,w9,h9=b9
flecha(s,f'M {x7+w7+2} {y7+40} L {x7+w7+8} {y7+40} L {x7+w7+8} {y9+h9/2} L {x9-3} {y9+h9/2}',col=OR,dash='8,6')
tag(s,x7+w7+12,y7+30,'información',12,col=OR,anchor='start')
# 9 -> 10
flecha(s,f'M {x9+w9/2} {y9+h9+2} L {b10[0]+b10[2]/2} {b10[1]-3}')
# 10 -> 1 mejora continua
x10,y10,w10,h10=b10
flecha(s,f'M {x10+w10+2} {y10+h10-30} L {W-4} {y10+h10-30} L {W-4} 111 L {b1[0]+b1[2]/2} 111 L {b1[0]+b1[2]/2} {b1[1]-3}',col=OR,dash='8,6',sw=2.5)
s.add(f'<text x="{W-14}" y="{(111+y10+h10-30)/2}" font-size="12" font-style="italic" fill="{OR}" text-anchor="middle" transform="rotate(-90 {W-11} {(111+y10+h10-30)/2})">mejora continua (L10159, art. 27): vuelve a definir</text>')
# notas
yn=yfin+16
for i,l in enumerate(['Registrar una actividad no acredita una meta: la meta se acredita con la salida asignada y su evidencia. La ley vincula el registro a procesos, proyectos y',
                       'productos; la asignación, las metas y la evaluación incluyen además los servicios. Una evaluación desfavorable no es por sí misma responsabilidad disciplinaria',
                       '(L10159, art. 21; LGAP, art. 211). Cada obligación lleva su base en las dos leyes; donde solo una la contiene, se indica.']):
    text(s,W/2,yn+i*19,l,13,italic=True,fill=INK2)
yl=yn+70
box(s,20,yl-14,40,20,None,None,fill=ROt,stroke=RO,r=4,sw=1.2); text(s,68,yl+1,'consecuencia legal',13,anchor='start',fill=INK2)
box(s,230,yl-14,40,20,None,None,fill=AMt,stroke=AM,r=4,sw=1.2); text(s,278,yl+1,'condición propia de la Ley 10159',13,anchor='start',fill=INK2)
flecha(s,f'M 520 {yl-4} L 566 {yl-4}'); text(s,574,yl+1,'secuencia',13,anchor='start',fill=INK2)
flecha(s,f'M 670 {yl-4} L 716 {yl-4}',col=VE); text(s,724,yl+1,'soporte',13,anchor='start',fill=INK2)
flecha(s,f'M 800 {yl-4} L 846 {yl-4}',col=OR,dash='8,6'); text(s,854,yl+1,'información y mejora',13,anchor='start',fill=INK2)
s.h=int(yl+20); s.save(D+'c4_contraste.svg'); print('B',s.h)
