import sys,math,subprocess
sys.path.insert(0,'/home/claude/figuras')
from svglib import *
R='/home/claude/recursos/'
def png(s,n):
    p=R+f'svg/{n}.svg'; s.save(p); subprocess.run(['rsvg-convert','-w','2100',p,'-o',R+f'png/{n}.png'],check=True)
def cabeza(s,kicker,tit,sub=None):
    text(s,40,52,kicker,22,anchor='start',italic=True,fill=AZ)
    text(s,40,100,tit,40,anchor='start',bold=True)
    if sub: text(s,40,140,sub,21,anchor='start',italic=True,fill=INK2,width=1120)
def pill(s,x,y,t,c):
    pw=len(t)*10+30; s.add(f'<rect x="{x-pw}" y="{y}" width="{pw}" height="30" rx="15" fill="{c}"/>'); text(s,x-pw/2,y+21,t,16,bold=True,fill='white')

# 1. Telaraña con doce hilos: dos columnas y el centro
N=[('El voto','elegido con los votos de los rufianes, a cambio de favores (p. 84)','Tema 15',AZ,AZt),
   ('Los tributos','contribuciones y tasas enormes; chantaje público (p. 84)','Tema 36',AM,AMt),
   ('La obra pública','trabajos públicos notoriamente descuidados (p. 84)','Tema 33',VE,VEt),
   ('Las cuentas','ignoradas a favor de contadores sobornados (p. 84)','Tema 14',PE,PEt),
   ('La policía','la mitad pagada y la otra mitad con miedo (p. 101)','Tema 4',RO,ROt),
   ('Los tribunales','testigos con miedo; coartada de seis ciudadanos y el concejal (pp. 81 y 113)','Tema 4',VI,VIt),
   ('La prensa','al editor del periódico lo señalan y lo golpean (pp. 100 y 105)','Tema 14',TE,TEt),
   ('Los vecinos','miedo y silencio entre dos ciudadanos libres (pp. 107 y 111)','Temas 15 y 16',GR,GRt),
   ('La economía','los pequeños propietarios salen del comercio (p. 99)','Tema 36',AM,AMt),
   ('La asociación','la orden caritativa en Chicago es la banda en Vermissa (pp. 72 y 137)','Tema 15',VE,VEt),
   ('La familia','el padre no se atreve a despedir al pretendiente de la logia (p. 80)','Tema 19',TE,TEt),
   ('El territorio','«su mandato del miedo» sobre todo el distrito (p. 123)','Tema 27',RO,ROt)]
s=SVG(1200,10); cabeza(s,'Para entender la captura','La telaraña de Vermissa','Doce hilos del gobierno local que la novela muestra en manos de una sola persona')
W=330; y0=185; gap=14
hs=[max(need_h(t,b,W,bfs=18,tfs=23,pad=30)+22,124) for t,b,*_ in N]
rows=6; colY=[y0,y0]; pos=[]
for i,h in enumerate(hs):
    c=0 if i<rows else 1; x=30 if c==0 else 1200-30-W; y=colY[c]; colY[c]+=h+gap; pos.append((x,y,h))
H=max(colY); cx,cy=600,(y0+H)/2
for r in (90,150,210):
    pts=' '.join(f'{cx+r*math.cos(math.radians(a)):.0f},{cy+r*1.6*math.sin(math.radians(a)):.0f}' for a in range(-90,270,30))
    s.add(f'<polygon points="{pts}" fill="none" stroke="#C9CED6" stroke-width="2"/>')
for i,(x,y,h) in enumerate(pos):
    c=N[i][3]; ex=x+W if x<600 else x; s.add(f'<line x1="{ex}" y1="{y+h/2}" x2="{cx}" y2="{cy}" stroke="{c}" stroke-width="3"/>')
for i,(x,y,h) in enumerate(pos):
    t,b,tm,c,ct=N[i]; box(s,x,y,W,h,t,b,fill=ct,stroke=c,tfs=23,bfs=18,tcol=c); pill(s,x+W-8,y+h-14,tm,c)
s.add(f'<circle cx="{cx}" cy="{cy}" r="112" fill="{ROt}" stroke="{RO}" stroke-width="6"/>')
text(s,cx,cy-24,'McGinty',34,bold=True,fill=RO); text(s,cx,cy+10,'concejal, comisario de carreteras y jefe de la logia',18,italic=True,width=190,fill=INK2)
text(s,600,H+30,'Holmes: «docenas de pequeños hilos que nos llevan vagamente hacia el centro de la telaraña» (Conan Doyle, s. f., p. 15)',19,italic=True,width=1100,fill=INK2)
s.h=H+80; png(s,'cap01_vermissa_telarana')

# 2. Dos telarañas
s=SVG(1200,10); cabeza(s,'Para entender la captura','Dos telarañas','Conan Doyle pone en la misma novela un poder que se esconde y otro que se exhibe')
F=[('Dónde está','Londres','Vermissa'),('Quién está en el centro','Un profesor de matemática (p. 5)','Un concejal y comisario de carreteras (p. 84)'),
   ('Qué lo protege','Su reputación: llamarlo criminal es difamarlo (p. 5)','Su cargo y el miedo de los testigos (p. 81)'),
   ('Cómo se ve su poder','No se ve','«La organización es patente y pública» (p. 101)'),
   ('El problema','Probar quién está detrás','Que las instituciones logren actuar')]
y=180; x0,x1,x2,w1,w2=40,330,770,420,390
box(s,x1,y,w1,64,'La telaraña de Moriarty',None,fill=VI,stroke=VI,tfs=23,tcol='white')
box(s,x2,y,w2,64,'La telaraña de McGinty',None,fill=RO,stroke=RO,tfs=23,tcol='white'); y+=80
for k,(a,b,c) in enumerate(F):
    h=max(need_h(None,b,w1,bfs=20,pad=30),need_h(None,c,w2,bfs=20,pad=30),70)
    text(s,x0,y+h/2+7,a,20,anchor='start',bold=True,width=270)
    box(s,x1,y,w1,h,None,b,fill=VIt,stroke=VI,bfs=20,bcol=INK)
    box(s,x2,y,w2,h,None,c,fill=ROt,stroke=RO,bfs=20,bcol=INK); y+=h+12
y+=10; t='Este libro estudia la segunda: la que usa los cargos y las competencias del gobierno local.'
h=need_h(None,t,1120,bfs=22,pad=36); box(s,40,y,1120,h,None,t,fill=VEt,stroke=VE,bfs=22,bcol=INK); s.h=y+h+40; png(s,'cap01_vermissa_dos')

# 3. Del rumor a la responsabilidad
s=SVG(1200,10); cabeza(s,'Para entender la captura','Del rumor a la responsabilidad','Cuatro escalones que no deben confundirse')
E=[('1. Lo que la gente sabe','lo que se comenta en el valle: «Los hombres son conocidos» (p. 101)',GRt,GR),
   ('2. Los indicios','lo que puede investigarse de forma objetiva',AMt,AM),
   ('3. La prueba','lo que puede acreditarse válidamente',AZt,AZ),
   ('4. La responsabilidad','lo que declara la autoridad competente, con debido proceso',VIt,VI)]
y=180
for i,(t,b,ct,c) in enumerate(E):
    x=40+i*90; w=1120-i*180+ (i*90); w=820; x=40+i*100
    h=max(need_h(t,b,w,bfs=20,tfs=24,pad=30),96); box(s,x,y,w,h,t,b,fill=ct,stroke=c,tfs=24,bfs=20,tcol=c)
    if i<3: arrow(s,x+60,y+h,x+160,y+h+30,sw=4)
    y+=h+30
y+=4
for t,c,ct in (('Que un hecho sea notorio no reemplaza la prueba, y que falte la prueba no autoriza a declarar culpable a nadie.',RO,ROt),
               ('En Vermissa todos sabían, y aun así seis ciudadanos y el concejal juraron la coartada (p. 113).',TE,TEt)):
    h=need_h(None,t,1120,bfs=21,pad=34); box(s,40,y,1120,h,None,t,fill=ct,stroke=c,bfs=21,bcol=INK); y+=h+12
s.h=y+30; png(s,'cap01_vermissa_escalones')

# 4. Ciclo de la solución incompleta
s=SVG(1200,10); cabeza(s,'Una hipótesis para examinar','La municipalidad del mínimo suficiente','Cuando el problema persiste y la solución se reparte como favor')
cx,cy,r=600,560,280
C=['Necesidad colectiva','Petición a la autoridad','Intervención parcial','El problema vuelve','Gratitud y nueva dependencia']
pts=[]
for i,t in enumerate(C):
    a=math.radians(-90+i*72); pts.append((cx+430*math.cos(a),cy+250*math.sin(a)))
for i in range(5):
    (x1,y1),(x2,y2)=pts[i],pts[(i+1)%5]; dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
    f0=0.30
    arrow(s,x1+dx*f0,y1+dy*f0,x1+dx*(1-f0),y1+dy*(1-f0),sw=4)
for i,(x,y) in enumerate(pts):
    c=RO if i in (3,4) else AM; ct=ROt if i in (3,4) else AMt
    box(s,x-120,y-42,240,84,C[i],None,fill=ct,stroke=c,tfs=22,tcol=c)
text(s,cx,cy+8,'p. 84',20,italic=True,fill=INK2)
y=cy+250+90
for t,c,ct in (('Bordes de la hipótesis: una reparación temporal puede estar justificada, y la falta de presupuesto no es por sí misma señal de corrupción.',GR,GRt),
               ('La pregunta: ¿lo que hizo el gobierno local cambió las condiciones de vida de la gente?',VE,VEt)):
    h=need_h(None,t,1120,bfs=21,pad=34); box(s,40,y,1120,h,None,t,fill=ct,stroke=c,bfs=21,bcol=INK); y+=h+12
s.h=y+30; png(s,'cap01_vermissa_minimo')

# 5. Distinga la falla de la captura (ejercicio)
K=[('El camino que no se termina','La municipalidad repara cada año el mismo camino y los daños vuelven. Hay informes técnicos sobre un drenaje deficiente.',['a) La corrupción está demostrada.','b) Hay un problema de gestión que debe investigarse.','c) La comunidad debe conformarse con las reparaciones.']),
   ('El favor político','Una autoridad condiciona de forma expresa la atención de una necesidad comunal al apoyo electoral de los vecinos.',['a) Es un ejercicio legítimo de la autonomía.','b) Es un posible mecanismo de clientelismo y de desviación de poder.','c) Es una forma ordinaria de participación.']),
   ('La persona servidora incómoda','Un funcionario presenta informes técnicos que contradicen a su jefatura y después recibe amenazas para que deje de informar.',['a) La lealtad exige que guarde silencio.','b) Toda discrepancia técnica es insubordinación.','c) Hay señales de intimidación que piden protección e investigación.']),
   ('La nueva administración','Cambian las autoridades electas, pero siguen las prácticas irregulares acreditadas, la dependencia y los obstáculos a la fiscalización.',['a) La captura terminó con las elecciones.','b) La red pudo sobrevivir al cambio de autoridades.','c) La nueva administración es culpable de forma automática.'])]
s=SVG(1200,10); cabeza(s,'Ejercicio','¿Falla de gestión o captura?','Cuatro casos para practicar sin llegar a conclusiones antes de tiempo')
y=180
for i,(t,cas,ops) in enumerate(K):
    hc=need_h(None,cas,1060,bfs=20,pad=20); ho=sum(len(wrap(o,20,1000))*26+8 for o in ops); h=56+hc+ho+16
    s.add(f'<rect x="30" y="{y}" width="1140" height="{h}" rx="12" fill="{GRt if i%2 else "white"}" stroke="#C9CED6" stroke-width="2"/>')
    text(s,60,y+38,f'Caso {i+1}. {t}',23,anchor='start',bold=True,fill=AZ)
    yy=y+56; text(s,60,yy+20,cas,20,anchor='start',width=1060,fill=INK); yy+=hc
    for o in ops:
        s.add(f'<rect x="64" y="{yy+4}" width="20" height="20" rx="4" fill="white" stroke="{VE}" stroke-width="3"/>')
        text(s,100,yy+22,o,20,anchor='start',width=1000,fill=INK2); yy+=len(wrap(o,20,1000))*26+8
    y+=h+12
text(s,40,y+30,'Respuestas: 1 b, 2 b, 3 c, 4 b. Ninguna basta para declarar responsabilidades: cada señal se confirma o se descarta con evidencia.',19,anchor='start',italic=True,width=1120,fill=INK2)
s.h=y+90; png(s,'cap01_vermissa_ejercicio')

# 6. Vermissa y la célula
V=[('El poder ocupa el centro','Dos personas ocupan el centro'),('Los recursos sostienen al grupo','Los recursos atienden necesidades colectivas'),
   ('Los servicios crean dependencia','Los servicios dan autonomía'),('La información protege al que manda','La información permite fiscalizar'),
   ('Se exige lealtad personal','Se exige probidad y legalidad'),('La participación legitima lo ya decidido','La participación ayuda a decidir'),
   ('El problema se administra','El problema se resuelve')]
s=SVG(1200,10); cabeza(s,'Para entender la captura','Vermissa y la célula','La telaraña tiene un contrario, y es el modelo de este libro (capítulo 3)')
y=185; box(s,40,y,520,64,'Vermissa',None,fill=RO,stroke=RO,tfs=25,tcol='white'); box(s,640,y,520,64,'La célula',None,fill=VE,stroke=VE,tfs=25,tcol='white'); y+=80
for a,b in V:
    h=max(need_h(None,a,520,bfs=22,pad=30),need_h(None,b,520,bfs=22,pad=30),66)
    box(s,40,y,520,h,None,a,fill=ROt,stroke=RO,bfs=22,bcol=INK); arrow(s,566,y+h/2,632,y+h/2,sw=4)
    box(s,640,y,520,h,None,b,fill=VEt,stroke=VE,bfs=22,bcol=INK); y+=h+12
s.h=y+30; png(s,'cap01_vermissa_celula')

# 7. Revise (nueve preguntas)
Cq=[('Tema 14','¿Se publican el presupuesto, las cuentas y los informes de auditoría, y se entregan cuando alguien los pide?'),
   ('Tema 14','¿Se atienden y se siguen las advertencias de la auditoría interna y de la Contraloría?'),
   ('Tema 36','¿Las tasas, las patentes y las licencias siguen reglas escritas, iguales para quien está en la misma situación?'),
   ('Capítulo 5','¿Las contrataciones muestran competencia real, o se adjudican una y otra vez a los mismos oferentes sin explicación?'),
   ('Capítulo 4','¿Los nombramientos responden a requisitos e idoneidad comprobados?'),
   ('Tema 33','¿La obra pública tiene un cronograma conocido y la denuncia del vecino recibe respuesta con plazo?'),
   ('Tema 4','¿La policía municipal tiene reglamento, selección por requisitos, control de la fuerza y coordinación con la Fuerza Pública?'),
   ('Tema 15','¿Las sesiones son abiertas y el vecino puede opinar o reclamar sin temor a represalias?'),
   ('Tema 16','¿Los datos que la municipalidad recoge tienen un fin, un límite y un responsable?')]
s=SVG(1200,10); cabeza(s,'Revise en su municipalidad','Los hilos que no deben tener dueño','Nueve preguntas: cada «no» señala un hilo que podría empezar a capturarse')
y=180
for i,(tm,q) in enumerate(Cq):
    h=max(need_h(None,q,860,bfs=22,pad=36),76)
    s.add(f'<rect x="30" y="{y}" width="1140" height="{h}" rx="12" fill="{GRt if i%2 else "white"}" stroke="#C9CED6" stroke-width="2"/>')
    s.add(f'<rect x="54" y="{y+h/2-18}" width="36" height="36" rx="6" fill="white" stroke="{VE}" stroke-width="4"/>')
    s.add(f'<rect x="106" y="{y+h/2-17}" width="140" height="34" rx="17" fill="{AZ}"/>'); text(s,176,y+h/2+7,tm,18,bold=True,fill='white')
    text(s,270,y+h/2-(len(wrap(q,22,860))-1)*22*1.25/2+8,q,22,anchor='start',width=860)
    y+=h+10
text(s,40,y+30,'Una señal de alerta no es una deficiencia demostrada, y una deficiencia no es todavía un incumplimiento acreditado.',19,anchor='start',italic=True,width=1120,fill=INK2)
s.h=y+70; png(s,'cap01_vermissa_revise')
print('ok')
