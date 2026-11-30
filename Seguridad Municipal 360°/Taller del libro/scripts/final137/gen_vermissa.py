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

# A. La telaraña
s=SVG(1200,1240); cabeza(s,'Para entender la captura','La telaraña de Vermissa','Ocho hilos del gobierno local que la novela muestra en manos de una sola persona')
cx,cy=600,660
for r in (150,250,350,450):
    pts=' '.join(f'{cx+r*math.cos(math.radians(a)):.0f},{cy+r*0.86*math.sin(math.radians(a)):.0f}' for a in range(-90,270,45))
    s.add(f'<polygon points="{pts}" fill="none" stroke="#C9CED6" stroke-width="2"/>')
N=[('El voto','elegido con los votos de los rufianes, a cambio de favores (p. 84)','Tema 15',AZ,AZt),
   ('Los tributos','contribuciones y tasas enormes; chantaje público (p. 84)','Tema 36',AM,AMt),
   ('La obra pública','trabajos públicos notoriamente descuidados (p. 84)','Tema 33',VE,VEt),
   ('Las cuentas','ignoradas a favor de contadores sobornados (p. 84)','Tema 14',PE,PEt),
   ('La policía','la mitad pagada y la otra mitad con miedo (p. 101)','Tema 4',RO,ROt),
   ('Los tribunales','la coartada la dan seis ciudadanos y el concejal (p. 113)','Tema 4',VI,VIt),
   ('La prensa','al editor del Herald lo señalan y lo golpean (pp. 100 y 105)','Tema 14',TE,TEt),
   ('Los vecinos','miedo y silencio: «oigo todo lo que pasa» (pp. 84 y 111)','Temas 15 y 16',GR,GRt)]
W,H=300,150
for i,(t,b,tm,c,ct) in enumerate(N):
    a=math.radians(-90+45*i); x=cx+455*math.cos(a); y=cy+400*math.sin(a)
    s.add(f'<line x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}" stroke="{c}" stroke-width="4"/>')
for i,(t,b,tm,c,ct) in enumerate(N):
    a=math.radians(-90+45*i); x=cx+455*math.cos(a)-W/2; y=cy+400*math.sin(a)-H/2
    x=min(max(x,20),1200-W-20)
    box(s,x,y,W,H,t,b,fill=ct,stroke=c,tfs=25,bfs=19,tcol=c)
    pw=len(tm)*10+30
    s.add(f'<rect x="{x+W-pw-8}" y="{y+H-14}" width="{pw}" height="30" rx="15" fill="{c}"/>'); text(s,x+W-8-pw/2,y+H+7,tm,16,bold=True,fill='white')
s.add(f'<circle cx="{cx}" cy="{cy}" r="125" fill="{ROt}" stroke="{RO}" stroke-width="6"/>')
text(s,cx,cy-30,'McGinty',38,bold=True,fill=RO)
text(s,cx,cy+8,'concejal, comisario de carreteras y jefe de la logia',19,italic=True,width=210,fill=INK2)
text(s,600,1185,'Holmes: «docenas de pequeños hilos que nos llevan vagamente hacia el centro de la telaraña» (Conan Doyle, s. f., p. 15)',19,italic=True,width=1100,fill=INK2)
png(s,'cap01_vermissa_telarana')

# B. Forma y fondo
F=[('Hay concejales electos','uno fue elegido con los votos de los rufianes, a cambio de favores','p. 84'),
   ('Se cobran contribuciones y tasas','el cobro funciona como chantaje','p. 84'),
   ('Hay cuentas y contadores','los contadores están sobornados','p. 84'),
   ('Hay policía','la mitad está pagada y la otra teme','p. 101'),
   ('Hay juicio y sentencia','el concejal da la coartada y el tribunal absuelve','p. 113'),
   ('Hay un periódico','al editor lo apalean por escribir','pp. 100 y 105'),
   ('Hay vecinos libres','dos de ellos no se atreven a hablar entre sí','p. 107')]
s=SVG(1200,10); cabeza(s,'Para entender la captura','Lo que se ve y lo que ocurre','En Vermissa ninguna institución desaparece: todas siguen en pie y sirven a otro')
y=185
box(s,40,y,520,64,'La forma: lo que se ve',None,fill=AZ,stroke=AZ,tfs=25,tcol='white')
box(s,640,y,520,64,'El fondo: lo que ocurre',None,fill=RO,stroke=RO,tfs=25,tcol='white'); y+=84
for a,b,p in F:
    h=max(need_h(a,None,520,bfs=22,tfs=23,pad=34),need_h(None,b+' ('+p+')',520,bfs=22,pad=34),76)
    box(s,40,y,520,h,a,None,fill=AZt,stroke=AZ,tfs=23,tcol=AZ)
    arrow(s,566,y+h/2,632,y+h/2,sw=4)
    box(s,640,y,520,h,None,b+' ('+p+')',fill=ROt,stroke=RO,bfs=22,bcol=INK)
    y+=h+14
y+=16; hh=need_h(None,'La captura conserva la forma y cambia el destinatario. Por eso este libro pregunta qué recibe la persona, y no solo si la institución existe.',1120,bfs=23,pad=40)
box(s,40,y,1120,hh,None,'La captura conserva la forma y cambia el destinatario. Por eso este libro pregunta qué recibe la persona, y no solo si la institución existe.',fill=VEt,stroke=VE,bfs=23,bcol=INK)
s.h=y+hh+40; png(s,'cap01_vermissa_forma')

# C. Revise en su cantón
C=[('Tema 14','¿Se publican el presupuesto, las cuentas y los informes de auditoría, y se entregan cuando alguien los pide?'),
   ('Tema 36','¿Las tasas, las patentes y las licencias siguen reglas escritas, iguales para quien está en la misma situación?'),
   ('Tema 33','¿La obra pública tiene un cronograma conocido y la denuncia del vecino recibe respuesta con plazo?'),
   ('Tema 4','¿La policía municipal tiene reglamento, selección por requisitos, control de la fuerza y coordinación con la Fuerza Pública?'),
   ('Tema 15','¿Las sesiones son abiertas y el vecino puede opinar o reclamar sin temor a represalias?'),
   ('Tema 16','¿Los datos que la municipalidad recoge tienen un fin, un límite y un responsable?')]
s=SVG(1200,10); cabeza(s,'Revise en su municipalidad','Los hilos que no deben tener dueño','Seis preguntas: cada «no» señala un hilo que podría empezar a capturarse')
y=180
for i,(tm,q) in enumerate(C):
    h=max(need_h(None,q,900,bfs=23,pad=40),80)
    s.add(f'<rect x="30" y="{y}" width="1140" height="{h}" rx="12" fill="{GRt if i%2 else "white"}" stroke="#C9CED6" stroke-width="2"/>')
    s.add(f'<rect x="54" y="{y+h/2-18}" width="36" height="36" rx="6" fill="white" stroke="{VE}" stroke-width="4"/>')
    s.add(f'<rect x="108" y="{y+h/2-17}" width="108" height="34" rx="17" fill="{AZ}"/>'); text(s,162,y+h/2+7,tm,18,bold=True,fill='white')
    text(s,240,y+h/2-(len(wrap(q,23,900))-1)*23*1.25/2+8,q,23,anchor='start',width=900)
    y+=h+10
s.h=y+30; png(s,'cap01_vermissa_revise')
print('ok')
