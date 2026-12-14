# Parte cada documento en fragmentos de ~1.800 caracteres por párrafos; guarda posiciones sobre el texto sin encabezado.
import json,os,re,sys
root=os.environ.get('ACERVO','/home/claude/muniverso-normativa')
fuentes=sys.argv[1].split('|'); out=open(sys.argv[2],'w',encoding='utf-8'); n=0
for l in open('docs.jsonl',encoding='utf-8'):
    d=json.loads(l)
    if d['fuente'] not in fuentes: continue
    t=open(os.path.join(root,d['ruta']),encoding='utf-8',errors='ignore').read()
    m=re.match(r'---\n.*?\n---\n',t,re.S); body=t[m.end():] if m else t
    pos=[(mm.start(),mm.end()) for mm in re.finditer(r'\S[\s\S]*?(?=\n\s*\n|\Z)',body)]
    ini=None; fin=None; o=0
    def emitir(a,b):
        global o,n
        txt=re.sub(r'\s+',' ',body[a:b]).strip()
        if len(txt)<120: return
        out.write(json.dumps({'ruta':d['ruta'],'o':o,'i':a,'f':b,'t':'passage: '+d['titulo'][:120]+' | '+txt[:2000]},ensure_ascii=False)+'\n'); o+=1; n+=1
    for a,b in pos:
        while b-a>2400:  # párrafo enorme: cortar
            if ini is not None: emitir(ini,fin); ini=None
            emitir(a,a+2000); a=a+1800
        if ini is None: ini,fin=a,b
        elif b-ini<=2000: fin=b
        else: emitir(ini,fin); ini,fin=a,b
    if ini is not None: emitir(ini,fin)
print(n)
