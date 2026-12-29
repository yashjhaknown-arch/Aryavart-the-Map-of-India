# Uttar Pradesh 2017: the source gives the turnout of each booth. One wrong cell of a row can be worked out from it: turnout - none of the above - all other candidates.
import pandas as pd,numpy as np,re,pickle,collections
from slip import prof,tab
from math import lgamma
B='work/booth/raw/';R=pickle.load(open(B+'pre/up2017v.pkl','rb'));C=pickle.load(open(B+'candv.pkl','rb'))['up2017v']
d=pd.read_csv('work/b14/up17/upvidhansabha2017.csv',usecols=['ac_id_09','booth_id_17','turnout_17','nota_17'],low_memory=False);d=d[d.booth_id_17.notna()]
I=collections.defaultdict(list);[I[(int(a),str(b))].append((t,n)) for a,b,t,n in zip(d.ac_id_09,d.booth_id_17,d.turnout_17,d.nota_17)];T=collections.Counter()
for seat,D in C.items():
    q,nm,_,m,u=D['seg'][0];x=R[q];V=np.array(x['v'],int);G=np.array([c[2] for c in D['of']],float);inv={j:i for j,i in m.items()};S=V.sum(0).astype(float);O=np.array([G[inv[j]] if j in inv else 0 for j in range(V.shape[1])]);E=S-O;p=prof(V)
    if p is None:continue
    P=.5*p+.5*(O+1)/(O+1).sum();TB,a0=tab(P);J=np.arange(V.shape[1]);W=[]
    for r in range(len(V)):
        z=I.get((int(seat),str(x['b'][r][0])),[])
        if len(z)!=1:continue
        t,n=z[0]
        if not np.isfinite(t) or t<30:continue
        n=0 if not np.isfinite(n) or n>.2*t else n;e=V[r].sum()+n-t
        if e>max(12,.03*t):W.append((float(e),r))
        T['rows checked']+=1;T['adds up']+=abs(e)<=max(5,.01*t)
    for e,r in sorted(W,reverse=True):
        best=None
        for k in np.where((V[r]>=e-3)&(E>=.45*e))[0]:
            w=V[r].copy();w[k]=max(0,round(w[k]-e));h=float(TB[J,np.minimum(w,4000)].sum())
            if best is None or h>best[0]:best=(h,int(k),int(w[k]))
        h0=float(TB[J,np.minimum(V[r],4000)].sum())
        if best and best[0]>h0+1.5:
            _,k,new=best;S[k]-=V[r,k]-new;E[k]-=V[r,k]-new;T['votes put right']+=V[r,k]-new;V[r,k]=new;T['cells put right']+=1
        else:T['too many votes, no proof which cell']+=1
    x['v']=V.astype(np.int32)
pickle.dump(R,open(B+'pre/up2017v.pkl','wb'),4);print(dict(T))
