# Rows of a table that have slipped by one column: a cell was lost (everything after it stands one column too far left) or one too many was read (one too far right).
# A row is compared with the usual shares of its seat (Dirichlet-multinomial). It counts as slipped only if the moved row is far more likely than the row as it stands.
import numpy as np
from math import lgamma,log
A=8.;N=4000
LG=np.array([lgamma(i+1) for i in range(N+1)])
def tab(p):
    a=np.maximum(A*p,.004);u=np.arange(N+1)
    G=np.empty((len(p),N+1))
    for j,x in enumerate(a):# lgamma(u+x)-lgamma(x)-lgamma(u+1) by running sums
        G[j,0]=0;G[j,1:]=np.cumsum(np.log((u[:-1]+x)/(u[:-1]+1)))
    return G,a.sum()
def prof(V,ok=None):
    s=V.sum(1);q=V[(s>60)&(ok if ok is not None else True)];q=q/q.sum(1,keepdims=True)
    if len(q)<20:return None
    q=np.sort(q,0);k=max(1,int(len(q)*.08));p=q[k:len(q)-k].mean(0)+1e-4# without the highest and the lowest twelfth
    return p/p.sum()
def move(v,kind,k,q,p):
    if kind in(1,3):return np.concatenate([v[:k],[0],v[k:q],v[q+1:]]),p[k]
    return np.concatenate([v[:k],v[k+1:q+1],[0],v[q+1:]]),p[q]
def fix(V,rounds=2,T1=13.,T2=5.,P0=None,cell=False):
    """→ moved table, kind for each row (0 none, 1 a cell lost, 2 one too many, 3 both), gain, expected share of the lost cell"""
    V=np.clip(np.asarray(V,int),0,N);n,m=V.shape;K=np.zeros(n,int);GA=np.zeros(n);LO=np.zeros(n);U=V.copy()
    if m<4 or n<25:return U,K,GA,LO
    ok=None
    for _ in range(rounds):
        p=prof(V,ok)
        if P0 is not None:p=P0 if p is None or np.abs(p-P0).sum()>.9 else .5*p+.5*P0# the official shares of the whole seat
        if p is None:return U,K,GA,LO
        G,a0=tab(p);C=np.array([lgamma(a0)-lgamma(t+a0)+lgamma(t+1) for t in range(N*2)]);s=V.sum(1);J=np.arange(m)
        a=G[J,V];l=np.zeros((n,m));r=np.zeros((n,m));l[:,:-1]=G[J[1:],V[:,:-1]];r[:,1:]=G[J[:-1],V[:,1:]]
        z=np.zeros((n,1));ca=np.hstack([z,a.cumsum(1)]);cl=np.hstack([z,l.cumsum(1)]);cr=np.hstack([z,r.cumsum(1)]);h0=ca[:,-1]+C[np.minimum(s,2*N-1)]
        best=np.full(n,-1e9);kk=np.zeros(n,int);x1=np.zeros(n,int);x2=np.zeros(n,int)
        for k in range(m):
            # a cell lost at k, one too many at q>=k (q=m-1: the last cell is the foreign one)
            for q in (range(k,k+1) if cell else range(k,m)):
                h=ca[:,k]+(cl[:,q]-cl[:,k])+(ca[:,-1]-ca[:,q+1])+C[np.minimum(s-V[:,q],2*N-1)]
                b=h>best;best[b]=h[b];kk[b]=1 if q==m-1 and not cell else 3;x1[b]=k;x2[b]=q
            # one too many at k, a cell lost at q>=k (q=m-1: the last candidate's cell fell off the end)
            for q in (() if cell else range(k,m)):
                h=ca[:,k]+(cr[:,q+1]-cr[:,k+1])+(ca[:,-1]-ca[:,q+1])+C[np.minimum(s-V[:,k],2*N-1)]
                b=h>best;best[b]=h[b];kk[b]=2 if q==m-1 else 4;x1[b]=k;x2[b]=q
        GA=best-h0;hit=GA>T1
        for _2 in range(2):# rows of one page slip together
            near=np.zeros(n,bool)
            for d in(1,2):near[d:]|=hit[:-d]&(kk[d:]==kk[:-d]);near[:-d]|=hit[d:]&(kk[:-d]==kk[d:])
            hit|=near&(GA>T2)
        for i in np.where(hit)[0]:# only what moves a real part of the votes
            u,_l=move(V[i],kk[i],x1[i],x2[i],p)
            if np.abs(u-V[i]).sum()/2<max(25,.08*V[i].sum()):hit[i]=False
        ok=~hit
    K=np.where(hit,kk,0);U=V.copy()
    for i in np.where(hit)[0]:
        U[i],LO[i]=move(V[i],K[i],x1[i],x2[i],p)
        if U[i].sum()<max(60,.3*V[i].sum()):K[i]=9# hardly anything is left: the row cannot be read
    return U,K,GA,LO

def forced(v,j,p):
    """the cell j of this row is a running number: the likeliest row without it → row, expected share of the cell that is then unknown"""
    m=len(v);G,a0=tab(p);best=None
    def ll(u):
        t=int(u.sum());return float(G[np.arange(m),np.minimum(u,N)].sum())+lgamma(a0)-lgamma(t+a0)+lgamma(t+1)
    for q in range(m):
        if q>=j:u=np.concatenate([v[:j],v[j+1:q+1],[0],v[q+1:]])
        else:u=np.concatenate([v[:q],[0],v[q:j],v[j+1:]])
        h=ll(u)
        if best is None or h>best[0]:best=(h,u,p[q])
    return best[1],best[2]
