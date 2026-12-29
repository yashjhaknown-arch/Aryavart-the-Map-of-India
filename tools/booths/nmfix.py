# Takes the names read by colnames.py over the assignment by sums: nmfix.py KEY [write]  (mt_KEY.pkl is changed, the old one kept as mt_KEY_0.pkl)
import pickle,sys,glob,os,shutil,numpy as np
from scipy.optimize import linear_sum_assignment as LSA
B='work/b14/'
def one(d,o):
    of,T,m=d['of'],np.array(d['T'],float),d['map'];O=np.array([c[2] for c in of],float);r=T.sum()/max(1,O.sum());k=len(T)
    c=np.minimum(np.abs(T[:,None]-r*O[None,:])/np.sqrt(r*O[None,:]+30),40);c[T[:,None]>O[None,:]*1.012+6]+=300
    for j,(t,s) in (o or {}).items():
        if s and max(s)>=70:
            s=np.array(s,float);w=100. if max(s)>=84 else 60.;c[j]+=w*(1-s/100)*1.6
    i,q=LSA(c);return dict(zip(i.tolist(),q.tolist())),c
def proven(old,new,o):# columns change hands in rings; a ring is taken only if the printed names speak for it in all of its columns but one
    out=dict(old);inv={c:j for j,c in old.items()};done=set();L=lambda j,c:o[j][1][c] if o and j in o and o[j][1] and c is not None else 0
    for j in new:
        if j in done or new[j]==old.get(j):continue
        ring=[j];k=j
        while True:
            k=inv.get(new[k])
            if k is None or k in ring:break
            ring.append(k)
        done|=set(ring);ok=sum(L(i,new[i])>=70 and L(i,new[i])>L(i,old.get(i))+8 for i in ring)
        if ok>=max(1,len(ring)-1) and k is not None:
            for i in ring:out[i]=new[i]
    return out
if __name__=='__main__':
    for k in [a for a in sys.argv[1:] if a!='write']:
        O={}
        for f in glob.glob(B+f'nm_{k}_[0-9]*.pkl'):O.update(pickle.load(open(f,'rb')))
        M=pickle.load(open(B+(f'mt_{k}_0.pkl' if os.path.exists(B+f'mt_{k}_0.pkl') and 'write' in sys.argv else f'mt_{k}.pkl'),'rb'));big=small=0;out=[];un=[]
        for n,o in sorted(O.items()):
            d=M[n];of=d['of'];t=sum(c[2] for c in of);m,c=one(d,o);m=proven(d['map'],m,o);ch=[j for j in m if m[j]!=d['map'].get(j)];r=sum(d['T'])/t
            seen=sum(1 for j,c2 in m.items() if o and j in o and o[j][1] and o[j][1][c2]>=70);bg=[j for j,c2 in m.items() if of[c2][2]>.05*t]
            un+=[(n,round(float(r),2),len(bg),sum(1 for j in bg if o and j in o and o[j][1] and o[j][1][m[j]]>=70))] if sum(1 for j in bg if o and j in o and o[j][1] and o[j][1][m[j]]>=70)<len(bg) else []
            if ch:
                b=[j for j in ch if of[m[j]][2]>.04*t or of[d['map'].get(j,0)][2]>.04*t]
                big+=bool(b);small+=not b
                if b:out.append((n,round(float(r),2),[(of[d['map'][j]][0][:13] if j in d['map'] else '-','→',of[m[j]][0][:13],int(d['T'][j]),(o or {}).get(j,('',0))[0][-22:]) for j in b]))
                d['map']=m
        print('==',k,'seats read',len(O),'bigger candidates changed',big,'only small ones',small,'| bigger ones without a readable name',un[:40])
        for x in out:print('  ',*x)
        if 'write' in sys.argv:
            if not os.path.exists(B+f'mt_{k}_0.pkl'):shutil.copy(B+f'mt_{k}.pkl',B+f'mt_{k}_0.pkl')
            pickle.dump(M,open(B+f'mt_{k}.pkl','wb'),4)
