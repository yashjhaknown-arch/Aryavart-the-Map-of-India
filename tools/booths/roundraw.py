# roundraw.py: the same check on every finished booth file: a row that is the sum of the two or more rows before it
import sys,pickle,glob,os,re,numpy as np
D='work/booth/raw/'
def find(V):
    V=np.asarray(V,int);o=[];S=V.sum(1)
    for i in range(2,len(V)):
        if S[i]<200 or (V[i]>0).sum()<3:continue
        s=np.zeros(V.shape[1],int)
        for j in range(i-1,max(-1,i-40),-1):
            if j in o:break
            s=s+V[j]
            if s.sum()>S[i]*1.02+3:break
            if i-j>=2 and np.abs(s-V[i]).sum()<=max(4,.004*S[i]):o.append(i);break
    return o
for f in sorted(glob.glob(D+'??????*l.pkl')):
    k=os.path.basename(f)[:-5]
    if not re.fullmatch(r'[a-z]{2}\d{4}v?',k):continue
    for r in pickle.load(open(f,'rb')):
        if len(r['v'])<4:continue
        o=find(r['v'])
        if o:print(k,r['n'],len(r['v']),[(i,str(r['b'][i])[:30],int(np.sum(r['v'][i]))) for i in o[:5]],len(o),flush=True)
print('done')
