# choose the reading of every station's coordinates: near the seat, near the stations with the next numbers, and as most of the seat -> out12/ps6.pkl (sid,hit,P2,w)
import pickle,numpy as np,shapely,collections
B='./';R=pickle.load(open(B+'out12/ps.pkl','rb'));sid,hit,P=pickle.load(open(B+'out12/ps2.pkl','rb'));G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'));ok,K,M,T=pickle.load(open(B+'out12/ps5.pkl','rb'));G=np.array(G,dtype=object)
no=np.array([int(''.join(c for c in str(R[i][2]) if c.isdigit()) or 0) for i in ok]);s=sid[ok];o=np.lexsort((no,s));X=np.column_stack([T[k][0] for k in K]);Y=np.column_stack([T[k][1] for k in K]);nK=len(K);pri0=np.array([.9 if k=='as is' else .06 if k=='dms' else .004 for k in K]);P2=P.copy();w=np.zeros(len(P));ch=np.full(len(P),-1);b=np.flatnonzero(np.r_[True,np.diff(s[o])!=0,True]);sw=0;stat=[]
for a,e in zip(b[:-1],b[1:]):
    q=o[a:e];n=len(q);D=np.minimum(M[q],40);x,y=X[q],Y[q];pi=pri0.copy();kx=np.cos(np.radians(y[:,0].mean()))*111.3;c=(D/1.5-np.log(pi)).argmin(1)
    for it in range(6):
        cx=x[np.arange(n),c];cy=y[np.arange(n),c]
        # middle of the six stations with the nearest numbers
        z=np.stack([np.roll(np.arange(n),i) for i in(-3,-2,-1,1,2,3)],1) if n>6 else np.tile(np.arange(n),(n,1));mx=np.median(cx[z],1);my=np.median(cy[z],1);dn=np.minimum(np.hypot((x-mx[:,None])*kx,(y-my[:,None])*111.3),40)
        cost=D/1.5+dn/3-np.log(pi)[None,:];c2=cost.argmin(1);f=np.bincount(c2,minlength=nK);pi=(f+pri0*8)/(n+8);same=(c2==c).all();c=c2
        if same and it:break
    r=ok[q];P2[r]=np.column_stack((x[np.arange(n),c],y[np.arange(n),c]));ch[r]=c;dd=M[q][np.arange(n),c];w[r]=1;stat.append((s[q[0]],n,(c>0).sum(),(dd==0).mean(),(M[q][:,0]==0).mean()))
print('readings used',{K[i]:int(v) for i,v in enumerate(np.bincount(ch[ch>=0],minlength=nK))})
S=np.array([r[1:] for r in stat],float);J=[r[0] for r in stat];ass=np.array([r[0]=='as' for r in R]);print('inside own outline before',(S[:,0]*S[:,3]).sum()/S[:,0].sum(),'after',(S[:,0]*S[:,2]).sum()/S[:,0].sum())
f=S[:,2];print('seats: below .3',(f<.3).sum(),'.3-.5',((f>=.3)&(f<.5)).sum(),'.5-.7',((f>=.5)&(f<.7)).sum(),'.7-.85',((f>=.7)&(f<.85)).sum(),'.85+',(f>=.85).sum());st=collections.defaultdict(lambda:[0,0,0]);
for j,r in zip(J,S):v=st[pr[j]['i'][:2]];v[0]+=r[0];v[1]+=r[0]*r[2];v[2]+=r[0]*r[3]
print({k:(round(v[2]/v[0],2),round(v[1]/v[0],2)) for k,v in sorted(st.items(),key=lambda x:x[1][1]/x[1][0])})
print('still low',[(pr[J[i]]['i'],pr[J[i]]['n'],round(f[i],2),int(S[i,0])) for i in np.argsort(f)[:70]])
from shapely import STRtree
Tr=STRtree(G);pt=shapely.points(P2);a,bb=Tr.query(pt,predicate='intersects');h=np.full(len(P2),-1)
for i,j in zip(a,bb):
    if h[i]<0 or j==sid[i]:h[i]=j
pickle.dump((sid,h,P2),open(B+'out12/ps6.pkl','wb'),protocol=5)
