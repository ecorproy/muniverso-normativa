import sys,json
from docx import Document
src=open('/home/claude/recursos/generar_caps.py').read().split("if __name__=='__main__':")[0]
src=src.replace("heads=[h for h in re.findall(r'^## (.+)$',open(L+f'{c}/out/{f}',encoding='utf-8').read(),re.M) if h!='Referencias']","heads=HEADS[c]")
d=Document('/home/claude/Seguridad Municipal 360 (final137).docx')
H1={'1. La red':'cap01','2. Lo local en el artículo 169':'cap02','3. El concepto':'cap03','4. La persona en el centro':'cap04',
    '5. Con qué se cumple: los medios':'cap05','6. Contrastar la medición':'cap06','Conclusión. Volver al núcleo':'conclusion'}
HEADS={};cur=None
for p in d.paragraphs:
    if p.style.name=='Heading 1': cur=H1.get(p.text.strip()); 
    if cur and p.style.name=='Heading 1' and cur not in HEADS: HEADS[cur]=[]
    elif cur and p.style.name=='Heading 2' and p.text!='Referencias': HEADS[cur].append(p.text)
OLD='''    half=(len(heads)+1)//2
    for i,h in enumerate(heads):
        col=0 if i<half else 1; row=i if i<half else i-half
        x=40+col*570; yy=y+row*52
        s.add(f'<circle cx="{x+22}" cy="{yy+24}" r="19" fill="{AZ}"/>'); text(s,x+22,yy+31,str(i+1),19,bold=True,fill='white')
        text(s,x+56,yy+32,h,22,anchor='start',width=490)
    s.h=y+half*52+40'''
NEW='''    half=(len(heads)+1)//2; ys=[y,y]
    for i,h in enumerate(heads):
        col=0 if i<half else 1; x=40+col*570; yy=ys[col]
        nl=len(wrap(h,22,490)); rh=max(52,nl*28+24)
        s.add(f'<circle cx="{x+22}" cy="{yy+24}" r="19" fill="{AZ}"/>'); text(s,x+22,yy+31,str(i+1),19,bold=True,fill='white')
        text(s,x+56,yy+32,h,22,anchor='start',width=490)
        ys[col]=yy+rh
    s.h=max(ys)+40'''
assert OLD in src; src=src.replace(OLD,NEW)
g={'HEADS':HEADS,'__name__':'gc'}; exec(src,g)
g['CAPS']['cap05']=('5. Con qué se cumple: los medios','Si el deber es municipal, ¿con qué medios puede cumplirlo la municipalidad sin dejar de ser ella quien responde?','')
g['CAPS']['cap06']=('6. Contrastar la medición','¿Qué distancias hay entre lo que la ley exige y lo que hoy se mide, por qué aparecen y cómo se nombran?','')
for c in HEADS: g['mapa_cap'](c); print(c,len(HEADS[c]))
