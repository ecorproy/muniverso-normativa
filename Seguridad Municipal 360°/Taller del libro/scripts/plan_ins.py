import re,json
plan=[]
for n in range(19,37):
    u=f't{n}'
    old=open(f'/home/claude/prof/{u}_antes.md').read(); new=open(f'/home/claude/libro/{u}/src/{u}.md').read()
    oh=re.findall(r'^## (.+)$',old,re.M); nh=re.findall(r'^## (.+)$',new,re.M)
    titulo=re.search(r'^# (.+)$',new,re.M).group(1).strip()
    for i,h in enumerate(nh):
        if h in oh: continue
        anc=next(x for x in nh[i+1:] if x in oh)
        plan.append((u,titulo,h,anc))
json.dump(plan,open('plan_ins.json','w'),ensure_ascii=False,indent=0)
for p in plan: print(p)
