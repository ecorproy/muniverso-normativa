import json,sys,time,urllib.request,os
URL='https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-ingesta-temporal'
TOK=open('.token').read().strip(); src=sys.argv[1]; marca=src+'.hecho'
hechos=set(open(marca).read().split('\n')) if os.path.exists(marca) else set(); log=open(marca,'a')
def post(filas):
    body=json.dumps({'modo':'fragmentos','filas':filas}).encode()
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(URL,data=body,headers={'content-type':'application/json','x-ingesta':TOK}),timeout=150))
        except Exception as e: print('reintento',i,(e.read().decode()[:200] if hasattr(e,'read') else e),flush=True); time.sleep(4*(i+1))
    raise SystemExit('falló')
lote=[];n=0;vistos=set()
for l in open(src):
    try: x=json.loads(l)
    except: continue
    k=x['ruta']+'#'+str(x['o'])
    if k in hechos or k in vistos: continue
    vistos.add(k); lote.append({'ruta':x['ruta'],'o':x['o'],'i':x['i'],'f':x['f'],'e':str(x['e'])})
    if len(lote)>=300:
        post(lote); [log.write(f['ruta']+'#'+str(f['o'])+'\n') for f in lote]; log.flush(); n+=len(lote); lote=[]
if lote: post(lote); [log.write(f['ruta']+'#'+str(f['o'])+'\n') for f in lote]; n+=len(lote)
print('fragmentos',n)
