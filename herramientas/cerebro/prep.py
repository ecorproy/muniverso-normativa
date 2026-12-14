import json,os,re,sys
root=os.environ.get('ACERVO','/home/claude/muniverso-normativa')
out=open('docs.jsonl','w',encoding='utf-8')
n=0
for dp,dn,fn in os.walk(root):
    dn[:]=[d for d in dn if d not in('.git','herramientas')]
    for f in fn:
        if not f.endswith('.md') or f in('README.md',) or f.startswith('Índice'): continue
        p=os.path.join(dp,f); rel=os.path.relpath(p,root)
        t=open(p,encoding='utf-8',errors='ignore').read()
        meta={}; body=t
        m=re.match(r'---\n(.*?)\n---\n',t,re.S)
        if m:
            body=t[m.end():]
            for l in m.group(1).splitlines():
                mm=re.match(r'([A-Za-z_áéíóúñ]+):\s*"?(.*?)"?\s*$',l)
                if mm: meta[mm.group(1)]=mm.group(2)
        body=re.sub(r'\n{3,}','\n\n',body).strip()
        fuente=rel.split('/')[0]; serie='/'.join(rel.split('/')[1:-1])
        titulo=meta.get('nombre') or meta.get('titulo') or f[:-3]
        head=' | '.join(x for x in [titulo,meta.get('numero',''),meta.get('materia',''),meta.get('temas',''),serie] if x)
        out.write(json.dumps({'ruta':rel,'fuente':fuente,'serie':serie,'titulo':titulo[:500],'numero':meta.get('numero',''),
          'fecha':meta.get('fecha',''),'materia':(meta.get('materia') or meta.get('temas') or '')[:1000],
          'municipalidad':meta.get('municipalidad') or meta.get('institucion') or meta.get('canton') or '',
          'estado':meta.get('estado',''),'enlace':meta.get('enlace',''),'emb_txt':('passage: '+head+'\n'+body[:1600]),
          'largo':len(body)},ensure_ascii=False)+'\n'); n+=1
print(n)
