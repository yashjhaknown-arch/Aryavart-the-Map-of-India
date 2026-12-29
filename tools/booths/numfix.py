# numbers of booths that hold two numbers glued together (serial number and booth number): 107100 = 107 and 100. numfix.py [write]
import pickle,collections,re,glob,os,sys,numpy as np
B='work/booth/raw/';W='write' in sys.argv;OK={'mh2024':('Khadakwasala','Aurangabad (West)','Nagpur North'),'mn2014':('',),'hp2024':('Chopal',),'mp2024':('Jaitpur',),'py2024':('Indira Nagar',),'wb2024':('Jagatdal',),'gj2019':('Dhrangadhra',)}# looked at one by one: elsewhere such numbers are real (parts of a seat, or numbers that run on through the Lok Sabha seat)
tot=0;seats=0;out=[]
def fix(b):
    n=len(b);cap=1.35*n+30;num=[]
    for z in b:
        m=re.match(r'\s*(\d+)\s*$',str(z[0] or ''));num.append(int(m[1]) if m else None)
    big=[i for i,k in enumerate(num) if k and k>cap]
    if len(big)<4:return {}
    # median offset between the two halves, taken from splits that rise by one from row to row
    new={};prev=None;last=None
    for i in range(n):
        k=num[i]
        if k is None:continue
        if k<=cap:prev=k;last=i;continue
        d=str(k);c=[]
        for j in range(1,len(d)):
            if d[j]=='0':continue
            p,q=int(d[:j]),int(d[j:])
            if p<=cap*1.6 and q<=cap*1.6:c.append((p,q))
        if not c:continue
        e=(prev+(i-last)) if prev is not None else i+1
        s=min(c,key=lambda t:min(abs(t[0]-e),abs(t[1]-e)));w=s[1] if abs(s[1]-e)<=abs(s[0]-e) else s[0]
        if abs(w-e)<=8:new[i]=(w,s);prev=w;last=i
    return new if len(new)>=.6*len(big) else {}
if __name__=='__main__':
    for f in sorted(glob.glob(B+'*.pkl')):
        k=os.path.basename(f)[:-4]
        if not re.fullmatch(r'[a-z]{2}20\d\dv?',k):continue
        R=pickle.load(open(f,'rb'));ch=False
        if not isinstance(R,list):continue
        for x in R:
            if not len(x.get('b',[])):continue
            if not any(x['n'].startswith(a) for a in OK.get(k,())):continue
            new=fix(x['b'])
            if new:
                seats+=1;tot+=len(new);out.append((k,x['n'][:18],len(x['b']),len(new),[(x['b'][i][0],w) for i,(w,s) in list(new.items())[:3]]))
                if W:
                    x['b']=[(str(new[i][0]),)+tuple(b[1:]) if i in new else b for i,b in enumerate(x['b'])];ch=True
        if ch:pickle.dump(R,open(f,'wb'),4)
    print(seats,'seats',tot,'booths');[print(*o) for o in sorted(out,key=lambda t:-t[3])[:40]]
