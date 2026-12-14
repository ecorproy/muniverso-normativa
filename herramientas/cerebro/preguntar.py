import json,sys,urllib.request
TOK=open(__import__('os').environ.get('TOKEN_PRUEBA_ARCHIVO','.token_prueba')).read().strip()
q=sys.argv[1]; extra=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
body=json.dumps({'pregunta':q,**extra}).encode()
try:
    r=urllib.request.urlopen(urllib.request.Request('https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-responder',data=body,headers={'content-type':'application/json','x-prueba':TOK}),timeout=170)
    d=json.load(r)
except urllib.error.HTTPError as e: d=json.loads(e.read())
json.dump(d,open('ultima.json','w'),ensure_ascii=False,indent=1)
print('proveedor:',d.get('proveedor'),'| s:',d.get('segundos'),'|',d.get('error',''))
print(d.get('respuesta',''))
print('\nFUENTES:'); [print(f" F{f['n']}",f['titulo'][:80],'|',f.get('fecha'),'|',(f.get('enlace') or '')[:70]) for f in d.get('fuentes',[])]
print('\nVERIFICACIÓN:',json.dumps(d.get('verificacion'),ensure_ascii=False)[:1500])
