# main stem of every river, ordered; both ends described so that the direction can be decided
import pickle,numpy as np,shapely,json,sys,time,re
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
B='./rv/'
T0=time.time();R=pickle.load(open(B+'rivers.pkl','rb'))
S=[r for r in R if r[2]=='major' or r[3]>=60000]
print(len(S))
kx=np.cos(np.radians(23))
def stem(g):
    P=[np.asarray(p.coords)[:,:2] for p in shapely.get_parts(g)]
    P=[p for p in P if len(p)>1]
    xy=np.vstack(P);n=len(xy);off=np.cumsum([0]+[len(p) for p in P]);q=xy*[kx,1]
    a=[];b=[];w=[]
    for i,p in enumerate(P):
        u=np.arange(off[i],off[i+1]-1);a.append(u);b.append(u+1);d=np.hypot(*(q[u+1]-q[u]).T);w.append(d)
    if len(P)>1:
        t=cKDTree(q);part=np.repeat(np.arange(len(P)),[len(p) for p in P])
        E=np.r_[off[:-1],off[1:]-1]
        D,I=t.query(q[E],k=min(12,n))
        for e,dd,ii in zip(E,D,I):
            for d,j in zip(np.atleast_1d(dd),np.atleast_1d(ii)):
                if j<n and part[j]!=part[e]:
                    if d<.012:a.append([e]);b.append([j]);w.append([d*1.01+1e-9])
                    break
    def G():
        A=np.concatenate(a);C=np.concatenate(b);W=np.concatenate(w);return coo_matrix((np.r_[W,W]+1e-12,(np.r_[A,C],np.r_[C,A])),shape=(n,n)).tocsr()
    g0=G();k,lab=connected_components(g0,False)
    # join what is still apart, nearest first
    while k>1:
        sz=np.bincount(lab);order=np.argsort(-sz);main=lab==order[0];tm=cKDTree(q[main]);im=np.where(main)[0];o=np.where(~main)[0];D,I=tm.query(q[o]);j=D.argmin()
        if D[j]>.6:break
        a.append([o[j]]);b.append([im[I[j]]]);w.append([D[j]*(1 if D[j]<.05 else 1.5)]);g0=G();k,lab=connected_components(g0,False)
        if time.time()-T0>85:break
    c=np.bincount(lab).argmax();s=np.where(lab==c)[0]
    d=dijkstra(g0,indices=s[0],directed=False);d[~np.isfinite(d)]=-1;A=d.argmax()
    d,pr=dijkstra(g0,indices=A,directed=False,return_predecessors=True);d[~np.isfinite(d)]=-1;Bn=d.argmax()
    path=[Bn]
    while path[-1]!=A and pr[path[-1]]>=0:path.append(pr[path[-1]])
    return xy[path]
def km(p):
    d=np.radians(np.diff(p,axis=0));m=np.radians((p[1:,1]+p[:-1,1])/2);return 6371*np.hypot(d[:,0]*np.cos(m),d[:,1])
O=[]
for r in S:
    p=stem(r[7]);O.append(dict(id=r[0],n=(r[1] or '').strip(),maj=r[2]=='major',L=r[3]/1000,ba=r[4],sb=r[5],p=p,km=float(km(p).sum()),gap=float(km(p).max())))
pickle.dump(O,open(B+'stems.pkl','wb'));print(time.time()-T0)
for o in sorted(O,key=lambda o:-o['km'])[:60]:print(f"{o['n']} {o['L']:.0f}>{o['km']:.0f} gap {o['gap']:.0f}",end=' ; ')
