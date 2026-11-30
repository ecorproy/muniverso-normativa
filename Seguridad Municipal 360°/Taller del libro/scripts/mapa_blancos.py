"""Lista las páginas con espacio en blanco al pie en un PDF y las clasifica: fin de unidad, antes de figura u otra."""
import sys,glob,re,subprocess,os,numpy as np
from PIL import Image
pdf=sys.argv[1]; umbral=float(sys.argv[2]) if len(sys.argv)>2 else 0.15
dd=pdf+'_g'; subprocess.run(['rm','-rf',dd]); os.makedirs(dd)
subprocess.run(['pdftoppm','-r','12','-gray',pdf,dd+'/p'],check=True)
pages=subprocess.run(['pdftotext','-layout',pdf,'-'],capture_output=True,text=True).stdout.split('\f')
imgs=set(int(l.split()[0]) for l in subprocess.run(['pdfimages','-list',pdf],capture_output=True,text=True).stdout.splitlines()[2:])
out=[]
for f in sorted(glob.glob(dd+'/p-*.pgm')):
    p=int(f.split('-')[-1][:-4]); a=np.array(Image.open(f)); h,w=a.shape
    body=a[int(h*.08):int(h*.88),int(w*.1):int(w*.9)]; rows=np.where((body<200).sum(1)>0)[0]
    if not len(rows): continue
    b=(body.shape[0]-rows[-1])/body.shape[0]
    if b<umbral or p>=len(pages): continue
    nx=[l.strip() for l in pages[p].splitlines() if l.strip()]
    first=nx[0] if nx else ''
    if re.match(r'^(\d+\. [A-ZÁÉÍÓÚ]|Cuadrante|Índice|Anexo|Conclusión|Introducción|Prólogo|Capítulo)',first): tipo='fin de unidad'
    elif p+1 in imgs: tipo='antes de figura'
    else: tipo='otra'
    out.append((p,round(b*22.35,1),tipo,first[:45]))
from collections import defaultdict
tot=defaultdict(float)
for o in out: tot[o[2]]+=o[1]
print('páginas',len(pages)-1,'| blanco (cm):',{k:round(v) for k,v in tot.items()})
for o in out:
    if o[2]!='fin de unidad': print(o)
