import json,os,re,sys,time,urllib.request
root=os.environ.get('ACERVO','/home/claude/muniverso-normativa')
URL='https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-ingesta-temporal'
TOK=open('.token').read().strip()
modo=sys.argv[1]; limite=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
hechos=set(open(f'hecho_{modo}.txt').read().split('\n')) if os.path.exists(f'hecho_{modo}.txt') else set()
log=open(f'hecho_{modo}.txt','a')
emb={}
if os.path.exists('emb.jsonl'):
    for l in open('emb.jsonl'):
        try: d=json.loads(l); emb[d['ruta']]=d['e']
        except: pass
def post(filas):
    body=json.dumps({'modo':modo,'filas':filas},ensure_ascii=False).encode()
    for i in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(URL,data=body,headers={'content-type':'application/json','x-ingesta':TOK}),timeout=150)
            return json.load(r)
        except Exception as e:
            err=e.read().decode()[:300] if hasattr(e,'read') else str(e); print('reintento',i,err,flush=True); time.sleep(3*(i+1))
    raise SystemExit('falló lote')
lote=[];tam=0;n=0;t0=time.time()
def flush():
    global lote,tam,n
    if not lote: return
    r=post(lote); n+=len(lote)
    for f in lote: log.write(f['ruta']+'\n')
    log.flush(); lote=[];tam=0
for l in open('docs.jsonl'):
    d=json.loads(l)
    if d['ruta'] in hechos: continue
    if modo=='vectores':
        if d['ruta'] not in emb: continue
        f={'ruta':d['ruta'],'e':str(emb[d['ruta']])}
        s=len(f['e'])
    else:
        t=open(os.path.join(root,d['ruta']),encoding='utf-8',errors='ignore').read()
        m=re.match(r'---\n.*?\n---\n',t,re.S); t=t[m.end():] if m else t
        f={k:d[k] for k in ('ruta','fuente','serie','titulo','numero','fecha','materia','municipalidad','estado','enlace','largo')}
        f['texto']=t[:400000]
        if d['ruta'] in emb: f['e']=str(emb[d['ruta']])
        s=len(f['texto'])+3000
    lote.append(f); tam+=s
    if tam>700000 or len(lote)>=150: flush()
    if n>=limite: break
flush()
print('enviados',n,'seg',int(time.time()-t0))
