import json,subprocess,shutil,re
plan=json.load(open('plan_ins.json')); a='/tmp/w_a.docx'; b='/tmp/w_b.docx'
vistos=[]
for u,tit,h,anc in plan:
    if (u,tit) in vistos: continue
    vistos.append((u,tit))
    r=subprocess.run(['python3','/home/claude/adenda_scripts/agrega_refs.py',a,b,tit,f'/home/claude/libro/{u}/chk_X/zz_referencias.md'],capture_output=True,text=True)
    if r.returncode: print('FALLA',u,r.stderr[-400:]); break
    shutil.move(b,a); print('==',u); print(r.stdout.strip())
