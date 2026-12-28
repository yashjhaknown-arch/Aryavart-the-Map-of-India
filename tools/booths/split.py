# one file with many segments → one file per segment: split.py FILE OUT 'regex of the first page of a segment' ['regex with the seat number'] 
import sys,re,subprocess,os
f,o,a=sys.argv[1:4];b=sys.argv[4] if len(sys.argv)>4 else None;P=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout.split('\f')[:-1];S=[]
os.makedirs(o,exist_ok=True)
for i,t in enumerate(P):
    if re.search(a,t,re.I|re.S) or not S:
        n=None
        if b:
            m=re.search(b,t,re.I|re.S);n=int(m.group(1)) if m else None
            if n is None and S:S[-1][2]=i;continue
            if S and S[-1][0]==n:S[-1][2]=i;continue
        S.append([n if b else len(S)+1,i,i])
    else:S[-1][2]=i
for n,x,y in S:
    if n is None:continue
    subprocess.run(['pdfseparate','-f',str(x+1),'-l',str(y+1),f,f'{o}/_%03d.pdf'],check=True);L=[f'{o}/_{i+1:03d}.pdf' for i in range(x,y+1)]
    if len(L)>1:subprocess.run(['pdfunite',*L,f'{o}/{n}.pdf'],check=True);[os.remove(q) for q in L]
    else:os.replace(L[0],f'{o}/{n}.pdf')
print(f.split('/')[-1],len(P),'pages →',len(S),'segments',[s[0] for s in S][:40])
