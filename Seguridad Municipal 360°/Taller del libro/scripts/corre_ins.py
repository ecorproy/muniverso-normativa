import json,subprocess,shutil,time
plan=json.load(open('plan_ins.json'))
src='/home/claude/Seguridad Municipal 360 (final133).docx'; a='/tmp/w_a.docx'; b='/tmp/w_b.docx'
shutil.copy(src,a)
for u,tit,h,anc in plan:
    t=time.time()
    r=subprocess.run(['python3','/home/claude/adenda_scripts/inserta_seccion.py',a,b,f'/home/claude/libro/{u}/chk_X/{u}.md',tit,h,anc],capture_output=True,text=True)
    if r.returncode: print('FALLA',u,h,r.stderr[-500:]); break
    shutil.move(b,a); print(u,r.stdout.strip(),round(time.time()-t,1))
