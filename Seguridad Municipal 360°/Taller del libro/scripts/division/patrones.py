import re,os,sys,json
L='/home/claude/libro/'
U=['intro','cap01','cap02','cap03','cap04']+[f't{i:02d}' for i in range(1,37)]+['conclusion','anexos']
def texto(u):
    p=L+u+'/chk_X/'; f=[x for x in os.listdir(p) if x.endswith('.md') and not x.startswith('zz') and not x.startswith('unido')][0]
    t=open(p+f,encoding='utf-8').read()
    t=t.split('\n## Referencias')[0]
    return t
def sin_citas(t):
    t=re.sub(r'"[^"\n]{0,2000}?"','"…"',t)   # comillas inglesas del libro
    t=re.sub(r'«[^»\n]{0,2000}?»','«…»',t)
    t=re.sub(r'^>.*$','',t,flags=re.M)
    t=re.sub(r'\([^()\n]*\d{4}[^()\n]*\)','()',t)  # citas parentéticas
    return t
P={'raya':r'—|–','no solo… sino':r'\bno sólo\b|\bno solo\b[^.]{0,80}\bsino\b','no se trata (solo )?de':r'\bno se trata\b',
'cabe (destacar|señalar|resaltar)':r'\bcabe (destacar|señalar|resaltar|mencionar)\b','es (importante|fundamental|crucial|clave) (señalar|destacar|subrayar|notar)':r'\bes (importante|fundamental|crucial|clave|esencial) (señalar|destacar|subrayar|notar|recordar|advertir)\b',
'crucial':r'\bcrucial(es)?\b','clave (adj)':r'\b(papel|punto|pieza|elemento|factor|aspecto|rol|herramienta|actor)(es)? clave\b','juega(n)? un papel':r'\bjuega(n)? un papel\b|\bdesempeña(n)? un papel\b',
'en el marco de':r'\ben el marco de\b','en definitiva':r'\ben definitiva\b','en esencia / en el fondo':r'\ben esencia\b|\ben el fondo\b','la verdadera pregunta':r'\bla verdadera (pregunta|cuestión)\b',
'panorama':r'\bpanorama\b','sienta las bases':r'\bsienta(n)? las bases\b','abordar':r'\babord(a|an|ar|ó|ado|ada|e|en)\b','fomentar':r'\bfoment(a|an|ar|e|en)\b','potenciar':r'\bpotenci(a|an|ar)\b',
'gerundio de remate':r', (garantizando|asegurando|reflejando|permitiendo|evidenciando|subrayando|destacando|fortaleciendo|promoviendo|fomentando|contribuyendo)\b',
'se erige / funge / sirve como':r'\bse erige\b|\bfunge como\b|\bsirve(n)? como\b','robusto':r'\brobust[oa]s?\b','integral (adj suelto)':r'\b(enfoque|abordaje|visión|respuesta) integral\b',
'no es X, es Y':r'\bNo es [^.]{1,60}\. Es\b','en conclusión / en resumen':r'\ben (conclusión|resumen|síntesis)\b','sin duda':r'\bsin duda\b','resulta (fundamental|clave|esencial|crucial)':r'\bresulta (fundamental|clave|esencial|crucial|indispensable)\b'}
if __name__=='__main__':
    tot={k:0 for k in P}; ej={k:[] for k in P}
    for u in U:
        t=sin_citas(texto(u))
        for k,p in P.items():
            for m in re.finditer(p,t,flags=re.I):
                tot[k]+=1
                if len(ej[k])<4: ej[k].append((u,t[max(0,m.start()-70):m.end()+50].replace('\n',' ')))
    for k in P: print(f'{tot[k]:4d}  {k}'); [print('      ',x) for x in ej[k][:3]]
