# which place list suits a whole election best? sets.py st2015v …  (score: how alike map neighbours vote, against random pairs; lower is better)
import pickle,sys,re,glob,os,collections,numpy as np
from scipy.spatial import cKDTree
B='work/booth/';R=B+'raw/'
def base(s):
    m=re.match(r'\s*(\d+)',str(s if s is not None else ''));return int(m[1]) if m else None
P0=pickle.load(open(B+'../out12/ps.pkl','rb'));XY=pickle.load(open(B+'../out12/ps8.pkl','rb'))[2];LI=collections.defaultdict(list)
for i,(st,ac,part,lo,la,an,bn) in enumerate(P0):
    x,y=XY[i];n=base(part)
    if x==x and y==y and 60<x<100 and n:LI[f'{st}-{ac}'].append((n,x,y))
def score(X,S,use):
    i=np.where(use)[0]
    if len(i)<40:return None
    T=cKDTree(X[i]);k=min(16,len(i));d,n=T.query(X[i],k=k);far=np.abs(i[n]-i[:,None])>4;c=np.cumsum(far,1);pick=far&(c<=3);D=np.abs(S[i[n]]-S[i][:,None,:]).mean(2);w=pick.sum(1);r=(D*pick).sum(1)/np.maximum(w,1)
    return r[w>0].mean()
K=np.array([.93,1])
def run(f):
    st,key=f[:2],f[2:];S0=pickle.load(open(R+f+'l.pkl','rb'));O={}
    for g in glob.glob(R+st+'20*l.pkl'):
        k=os.path.basename(g)[2:-5]
        if k==key:continue
        for x in pickle.load(open(g,'rb')):
            if not x['ac'] or not len(x['b']):continue
            s=np.asarray(x['s']);ok=np.isin(s,(1,2,3,4))
            if ok.mean()>.6:O.setdefault(x['ac'],{})[k]=sorted((base(b[0]),float(u),float(v)) for b,u,v,q in zip(x['b'],x['x'],x['y'],ok) if q and u==u and base(b[0]))
    A=collections.defaultdict(lambda:[0,0,0,0]);tot=0
    for x in S0:
        s=np.asarray(x['s']);n=len(s)
        if not x['ac'] or n<60 or (s==5).mean()<.6:continue
        V=np.asarray(x['v'],float);t=V.sum(1);sh=V[:,np.argsort(-V.sum(0))[:3]]/np.maximum(t,1)[:,None];X0=np.column_stack([np.array(x['x'],float),np.array(x['y'],float)]);ok=(t>50)&(X0[:,0]==X0[:,0]);no=[base(b[0]) for b in x['b']]
        c0=score(X0*K,sh,ok)
        if c0 is None:continue
        q=np.random.default_rng(1).permutation(n);rd=np.abs(sh[q]-sh)[ok].mean();tot+=n;mx=max([q for q in no if q] or [0])
        for nm,L in [('list',sorted(LI.get(x['ac'],[])))]+list(O.get(x['ac'],{}).items()):
            if len(L)<40:continue
            N=np.array([l[0] for l in L]);P=np.array([l[1:] for l in L]);full=N.max();C={}
            j=np.array([np.abs(N-q).argmin() if q is not None else -1 for q in no]);Y=P[j].copy();Y[j<0]=np.nan
            if sum(q is not None for q in no)>.9*n:
                if abs(mx/full-1)<.03:C[nm+' number3']=Y
                if mx<=full*1.06:C[nm+' number']=Y
            if mx>.8*full:C[nm+' order']=P[np.clip(np.round(np.arange(n)*(len(L)-1)/max(1,n-1)).astype(int),0,len(L)-1)]
            for k,Y in C.items():
                Y=np.where((s==5)[:,None],Y,X0);Y=np.where(Y==Y,Y,X0);q=score(Y*K,sh,ok)
                if q is not None:a=A[k];a[0]+=1;a[1]+=n;a[2]+=n*c0/rd;a[3]+=n*q/rd
    r=sorted(((a[3]-a[2])/max(tot,1),k,a[0],a[1],round(a[2]/a[1],3),round(a[3]/a[1],3)) for k,a in A.items())
    print(f,tot,' | '.join(f'{k}: {m} seats {o}>{w} gain {g:.4f}' for g,k,m,_,o,w in r[:3]),flush=True)
for f in sys.argv[1:]:run(f)
