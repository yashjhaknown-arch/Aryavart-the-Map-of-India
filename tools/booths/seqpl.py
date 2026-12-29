# places for booths of which only the number is known: the numbers of two lists of the same seat are laid side by side (a shift that may change along the list), the booths known in both show the shift
import pickle,collections,re,numpy as np,glob,os,sys
B='work/booth/'
def base(s):
    m=re.match(r'\s*(\d+)',str(s or ''));return int(m[1]) if m else None
km=lambda ax,ay,bx,by:np.hypot((ax-bx)*np.cos(np.radians(ay)),ay-by)*111.2
def shift(no,xy,known,L,mx,W=None):
    """no: numbers of the booths, xy: places (n,2), known: bool; L: {number:(x,y)}; returns the number in L that belongs to each booth (float array, nan if none) and the cost"""
    ml=max(L);W=W or int(min(60,max(12,abs(ml-mx)*1.5+10)));S=np.arange(-W,W+1);K=len(S);idx=np.argsort(no);N=np.full(ml+2*W+max(no)+5,np.nan);NY=N.copy()
    for k,(a,b) in L.items():N[k+W]=a;NY[k+W]=b
    # expected shift grows evenly to the difference of the lengths
    C=np.zeros(K);bk=[];exp=(ml-mx);prev=None;C=np.abs(S)*.15;order=[]
    for t in idx:
        n=no[t]
        if prev is not None:
            step=max(1,n-prev);a=.9/min(step,6)**.5
            D=C.copy();arg=np.arange(K)
            # change of the shift costs a fixed amount and a little by its size
            m=int(np.argmin(C));best=C[m]+2.2
            # distance transform with slope
            for i in range(1,K):
                if D[i-1]+a<D[i]:D[i]=D[i-1]+a;arg[i]=arg[i-1]
            for i in range(K-2,-1,-1):
                if D[i+1]+a<D[i]:D[i]=D[i+1]+a;arg[i]=arg[i+1]
            w=D>best;D[w]=best;arg[w]=m;C=D;bk.append(arg)
        if known[t]:
            p=n+S+W;ok=(p>=0)&(p<len(N));d=np.full(K,3.);v=np.where(ok,N[np.clip(p,0,len(N)-1)],np.nan);u=np.where(ok,NY[np.clip(p,0,len(N)-1)],np.nan);z=km(v,u,xy[t,0],xy[t,1]);d=np.where(np.isnan(z),1.6,np.minimum(z,3.));C=C+d*.8
        prev=n;order.append(t)
    C=C+np.abs(S-exp)*.15;k=int(np.argmin(C));out=np.full(len(no),np.nan);out[order[-1]]=no[order[-1]]+S[k]
    for i in range(len(bk)-1,-1,-1):k=int(bk[i][k]);out[order[i]]=no[order[i]]+S[k]
    return out
def place(no,xy,known,lists,mx):
    """lists: [(L, weight)] best first → places and a quality for the booths that are not known"""
    X=np.full((len(no),2),np.nan);Q=np.zeros(len(no),int)
    for li,L in enumerate(lists):
        if len(L)<15:continue
        m=shift(no,xy,known,L,mx)
        for j in np.where(~known&(Q==0))[0]:
            k=m[j]
            if k==k and int(k) in L:X[j]=L[int(k)];Q[j]=li+1
    return X,Q
