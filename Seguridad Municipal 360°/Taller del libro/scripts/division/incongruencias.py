import re,sys,unicodedata
sys.path.insert(0,'/home/claude/division')
from patrones import U,texto
from collections import defaultdict,Counter
T={}
for u in U:
    if u.startswith('t'):
        T[int(u[1:])]=texto(u).split('\n',1)[0].lstrip('# ').split('. ',1)[1]
def nz(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
STOP=set('y de la el los las del en a o para con sus su por personas persona'.split())
KW={n:[w for w in re.findall(r'\w+',nz(t)) if w not in STOP and len(w)>3] for n,t in T.items()}
num=lambda u: int(u[1:]) if u.startswith('t') else None
print('== A. Remisiones a temas con palabra clave de otro tema')
for u in U:
    t=texto(u)
    for m in re.finditer(r'\btemas? (\d+)\b',t):
        n=int(m.group(1))
        if n<1 or n>36: print('  FUERA DE RANGO',u,m.group(0)); continue
        ctx=nz(t[max(0,m.start()-90):m.end()+90])
        mine=any(k in ctx for k in KW[n])
        otros=[o for o in KW if o!=n and o!=num(u) and any(re.search(r'\b'+k+r'\b',ctx) for k in KW[o][:2]) and not re.search(r'\btemas? [\d, y]*\b'+str(o)+r'\b',ctx)]
        if not mine and otros: print(' ',u,'→ tema',n,f'({T[n]})','| sugiere',[f'{o} {T[o]}' for o in otros][:2],'|',t[max(0,m.start()-90):m.end()+60].replace('\n',' '))
print('== G. Dirección temporal de remisiones')
for u in U:
    if not u.startswith('t'): continue
    t=texto(u); me=num(u)
    for m in re.finditer(r'[^.]*\btemas? (\d+)\b[^.]*\.',t):
        n=int(m.group(1)); s=m.group(0)
        if re.search(r'\b(se verá|veremos|más adelante|estudiará|tratará)\b',s) and n<me: print('  futuro→anterior',u,'|',s.strip()[:200])
        if re.search(r'\b(se vio|vimos|ya estudió|ya mostró|estudió|anterior)\b',s) and n>me and 'anterior' not in s[:0]: print('  pasado→posterior',u,'|',s.strip()[:200])
print('== B. Cifras de municipalidades/cantones')
c=Counter()
for u in U:
    for m in re.finditer(r'\b(\d{2,3}|ochenta y \w+|setenta y \w+) (municipalidades|cantones|concejos municipales de distrito|gobiernos locales)\b',texto(u)): c[(m.group(0))]+=1; print(' ',u,'|',texto(u)[max(0,m.start()-60):m.end()+40].replace('\n',' '))
print('== D. Terminología prohibida')
for u in U:
    for m in re.finditer(r'Sala IV|Sala Cuarta|consulta a un abogado',texto(u)): print(' ',u,m.group(0))
print('== E. Nombres de leyes por número (variantes en prosa)')
V=defaultdict(Counter)
for u in U:
    for m in re.finditer(r'Ley N\.° ([\d.]+)\s*(?:\[[^\]]*\])?,\s*([A-ZÁÉÍÓÚ][^(\[;:]{5,90}?)\s*\((\d{4})',texto(u)):
        V[m.group(1)][(m.group(2).strip().rstrip(','),m.group(3))]+=1
for k,v in V.items():
    if len(v)>1: print(' ',k,dict(v))
