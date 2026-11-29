"""Figura 13 (v2, 29-11-2026): proceso y proyecto no son etapas previas al servicio, y el servicio no es
etapa previa al producto. Ambos (bien o servicio) son salidas; el producto, en este libro, es la salida recibida."""
import sys; sys.path.insert(0,'/home/claude/figuras')
from svglib import *
src=open('/home/claude/adenda_scripts/figuras_diagramas_cap04.py').read()
exec(src.split('# =====')[0])
s=SVG(W,1000)
text(s,W/2,44,'El orden del trabajo',28,bold=True)
box(s,40,70,330,84,'Proceso','ordena la labor',fill=GRt,stroke=GR,tcol=GR,tfs=22,bfs=17)
box(s,40,166,330,84,'Proyecto','una meta con plazo',fill=AZt,stroke=AZ,tcol=AZ,tfs=22,bfs=16)
box(s,430,70,340,180,'Salida','un bien (la acera construida) o un servicio (la basura recogida)',fill=AZm,stroke=AZ,tcol=AZ,tfs=25,bfs=18)
box(s,830,70,330,180,'La persona la recibe','eso es lo que este libro llama producto',fill=TEt,stroke=TE,tcol=TE,tfs=24,bfs=18,sw=4)
arrow(s,372,112,426,150); arrow(s,372,208,426,170); arrow(s,772,160,826,160)
text(s,W/2,272,'En el servicio, producción y consumo son simultáneos (Mallar, 2010).',17,italic=True,fill=INK2)
text(s,W/2,294,'La ley los enumera como procesos, proyectos, productos y servicios, pero vincula el registro diario',17,italic=True,fill=INK2)
text(s,W/2,316,'a "dichos procesos, proyectos y productos" (Ley 2166, art. 48; Ley 10159, art. 29).',17,italic=True,fill=INK2)
s.add('<line x1="40" y1="334" x2="1160" y2="334" stroke="#1E2A38" stroke-width="2"/>')
box(s,40,350,420,300,'Actividad interna','Un oficio archivado. Un informe que nadie usa. Un trámite que pasó de una oficina a otra.',fill=GRt,stroke=GR,tcol=GR,dash='10,7',tfs=27,bfs=22)
box(s,740,350,420,300,'Producto recibido','La basura recogida. La acera construida. La solicitud resuelta en plazo.',fill=TEt,stroke=TE,tcol=TE,tfs=27,bfs=22,sw=4)
arrow(s,465,500,734,500,sw=4)
text(s,600,460,'solo cuenta',20,italic=True,fill=INK2)
text(s,600,546,'si el expediente',18,italic=True,fill=INK2); text(s,600,568,'termina en algo que',18,italic=True,fill=INK2); text(s,600,590,'una persona recibió',18,italic=True,fill=INK2)
s.add(f'<ellipse cx="600" cy="755" rx="430" ry="70" fill="{TEt}" stroke="{TE}" stroke-width="4"/>')
text(s,600,766,'¿Qué recibió la persona y quién se lo prestó?',29,bold=True,fill=TE)
foot=['Servir a cada administrado (LGAP, art. 114) y leer las normas por su fin (LGAP, art. 10).',
      'Ninguna evaluación contra reglas unívocas de la ciencia o de la técnica (LGAP, art. 16).',
      'Premiar el desempeño deficiente viola la idoneidad comprobada (voto 2025-008201).']
y=880
for f in foot: text(s,W/2,y,f,20,fill=INK2); y+=34
s.save(D+'c4_contraste.svg'); print('svg')
