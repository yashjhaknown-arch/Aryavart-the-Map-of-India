# trust in every station: no straight lines, no heaps, near enough to its seat -> out12/ps7.pkl (sid, hit, P2, w)
import pickle,numpy as np,shapely,collections
from multiprocessing import Pool
B='./';sid,h,P2=pickle.load(open(B+'out12/ps8.pkl','rb'));_,_,P=pickle.load(open(B+'out12/ps2.pkl','rb'));G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'));R=pickle.load(open(B+'out12/ps.pkl','rb'))
o=np.argsort(sid,kind='stable');ss=sid[o];st=np.searchsorted(ss,np.arange(len(G)));en=np.searchsorted(ss,np.arange(len(G)),side='right')
def lines(s):
    q=o[st[s]:en[s]];n=len(q)
    if n<20:return s,[],[]
    kx=np.cos(np.radians(P[q,1].mean()))*111.3;x=P[q,0]*kx;y=P[q,1]*111.3;u,iv=np.unique(np.round(np.column_stack((x,y)),2),axis=0,return_inverse=True);m=len(u);rng=np.random.default_rng(3);alive=np.ones(m,bool);bad=np.zeros(m,bool);info=[]
    for _ in range(5):
        I=np.where(alive)[0]
        if len(I)<14:break
        i=rng.choice(I,500);j=rng.choice(I,500);d=np.hypot(*(u[j]-u[i]).T);k=d>2.5;i,j,d=i[k],j[k],d[k]
        if not len(i):break
        A=(u[j]-u[i])/d[:,None];rx=(u[None,:,0]-u[i,0][:,None])*A[:,1][:,None]-(u[None,:,1]-u[i,1][:,None])*A[:,0][:,None];ins=(np.abs(rx)<.06)&alive[None,:];c=ins.sum(1);t=c.argmax()
        if c[t]<max(12,.05*m):break
        z=ins[t];along=(u[z]-u[i[t]])@A[t]
        # what chance would put into such a strip: the neighbours to the left and right of it
        side=((np.abs(rx[t])>=.06)&(np.abs(rx[t])<.42)&alive).sum()/6
        if c[t]<4*side+8 or np.ptp(along)<3:break
        bad|=z;alive&=~z;info.append((int(z.sum()),round(float(np.ptp(along)),1)))
    return s,q[bad[iv]],info
if __name__=='__main__':
    with Pool(4) as p:L=p.map(lines,range(len(G)),chunksize=20)
    w=np.ones(len(P2));w[sid<0]=0;ln=np.zeros(len(P2),bool)
    for s,q,i in L:
        if len(q):ln[q]=True
    print('on lines',ln.sum(),'in seats',sum(1 for l in L if len(l[1])),collections.Counter(pr[l[0]]['i'][:2] for l in L if len(l[1])).most_common(12));print([(pr[l[0]]['i'],pr[l[0]]['n'],l[2]) for l in sorted(L,key=lambda l:-len(l[1]))[:14]])
    k=np.round(P2,5);_,iv,c=np.unique(k,axis=0,return_inverse=True,return_counts=True);c=c[iv.ravel()];w[c>14]*=.3;w[c>25]=0;w[ln]=0
    import pandas as pd
    ns=pd.Series(sid).groupby(iv.ravel()).transform('nunique').values;w[(ns>1)&(c>1)]*=.4
    g=np.array(G,dtype=object);v=sid>=0;d=np.zeros(len(P2));pt=shapely.points(P2);i=np.where(v&(h!=sid))[0];d[i]=shapely.distance(g[sid[i]],pt[i])*108;hu=np.array([p['i'][:2]=='uk' and 25<=int(p['i'][3:])<=35 for p in pr]);w[v&hu[sid]&(P[:,1]<29.3)]=0;ass=np.array([r[0]=='as' for r in R])
    far=(d>=8)&~ass;print('further than 8 km from the seat',(far&(w>0)).sum());n0=np.bincount(sid[v&(w>0)],minlength=len(G));nf=np.bincount(sid[v&(w>0)&far],minlength=len(G));print('seats with many far ones',[(pr[s]['i'],pr[s]['n'],int(nf[s]),int(n0[s])) for s in np.argsort(-nf/np.maximum(1,n0))[:40] if nf[s]>.2*n0[s]]);w[far]=0
    n=np.bincount(sid[v&(w>0)],minlength=len(G));a=np.bincount(sid[v&(w>0)&(h==sid)],minlength=len(G));f=a/np.maximum(1,n);H=[s for s in range(len(G)) if n[s]>=10 and pr[s]['i'][:2]!='as'];print('good stations',int((w>0).sum()),'inside',round(a.sum()/n.sum(),3),'seats',len(H),'below .3',sum(f[s]<.3 for s in H),'.3-.5',sum(.3<=f[s]<.5 for s in H),'.5-.7',sum(.5<=f[s]<.7 for s in H),'.7-.85',sum(.7<=f[s]<.85 for s in H),'.85+',sum(f[s]>=.85 for s in H));print('few',[(pr[s]['i'],int(n[s])) for s in range(len(G)) if 0<n[s]<25 and en[s]-st[s]>40])
    pickle.dump((sid,h,P2,w),open(B+'out12/ps7.pkl','wb'),protocol=5)
