"""Compara los cortes de página del último render de Word (lastRenderedPageBreak) con un PDF de LibreOffice de la misma unidad."""
import sys,re,subprocess
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def inicios(docxml):
    body=etree.parse(docxml).getroot().find(W+'body'); cnt=0; st=[]
    for e in body:
        for r in e.iter(W+'r'):
            if r.find(W+'lastRenderedPageBreak') is not None:
                cnt+=1; txt=''; nx=r
                while nx is not None and len(txt)<40:
                    txt+=''.join(x.text or '' for x in nx.iter(W+'t')); nx=nx.getnext()
                st.append((cnt+1,re.sub(r'\s+',' ',txt)[:30]))
    return st
if __name__=='__main__':
    docxml,pdf,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    w=[s for s in inicios(docxml) if a<=s[0]<=b]
    pages=subprocess.run(['pdftotext','-layout',pdf,'-'],capture_output=True,text=True).stdout.split('\f')[1:]
    ok=0; bad=[]
    for (pg,tx),lo in zip(w,pages):
        n=re.sub(r'\s+',' ',lo)
        if not tx.strip() or tx.strip()[:15] in n[:500]: ok+=1
        else: bad.append((pg,tx[:25],n.strip()[:40]))
    print('coinciden',ok,'de',len(w)); print(bad[:10])
