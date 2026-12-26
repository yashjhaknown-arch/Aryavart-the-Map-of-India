# mix.py <states> : where names and politicians fit the open old map clearly better than the corrected one, and the voters allow it, the open map stays as it is
import pickle,sys,os,collections,time,numpy as np,scipy.ndimage as nd
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
from old3 import CODE
from same12 import same
from oldperm import voters
ON,EV,PRE,NM=pickle.load(open(B+'out12/x14/ch15x.pkl','rb'));LAM=1.2;FREE=np.log(1.5)
PAINT={('mh',42):((43,39),[(19.1635,72.8465,1.3),(19.163,72.860,.9)]),('mh',41):((42,),[(19.138,72.862,1.25)])}   # Goregaon stood west and east of its station
def one(st):
    t0=time.time();f=B+f'out12/old/bal/{st}.npz';b=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));a=pickle.load(open(B+f'out12/old/raw/{st}_o.pkl','rb'))
    if os.environ.get('FRESH') or not os.path.exists(f):np.savez_compressed(f,O=b['O'])
    C=np.load(f)['O'].astype(np.int32);A=a['O'].astype(np.int32);M=b['M'].astype(np.int32);ids=b['ids'];og=b['og'];n=len(og);m=len(ids);P=np.load(B+f'out12/old/{st}_p.npy').astype(np.float64)+1e-6;h,w=C.shape;c=CODE[st];M=np.where((M>=0)&(M<m),M,m)
    if st in('ap','ts'):z=pickle.load(open(B+f"out12/old/{'ts' if st=='ap' else 'ap'}_z.pkl",'rb'))[0].sum(0)
    else:z=np.zeros(n)
    def Zof(O):v=O>=0;return np.bincount(M[v]*n+O[v],P[v],minlength=(m+1)*n).reshape(m+1,n)
    ZA,Z=Zof(A),Zof(C)
    # voters: what each seat should hold, measured over a wider area on the open map
    e=voters(c);T=ZA.sum(0)+z;E=np.array([e.get(q[1],np.nan) for q in og],float);ok=(T>500)&(E>0);kd=pickle.load(open(B+'out12/old/shift.pkl','rb'))[st][1];good=ok&(kd<2);E=E*np.median(T[good]/E[good]);g=A>=0
    yy,xx=np.nonzero(g);cn=np.maximum(np.bincount(A[g],minlength=n),1);ck=a['r']*111.2;cl=np.cos(np.radians(a['y1']-a['r']*h/2));cx=np.bincount(A[g],xx,minlength=n)/cn*ck*cl;cy=np.bincount(A[g],yy,minlength=n)/cn*ck;rk=np.sqrt(cn/np.pi*cl)*ck
    D=np.hypot(cx[:,None]-cx[None],cy[:,None]-cy[None]);d0=np.maximum(0,D-.6*(rk[:,None]+rk[None]));s=np.maximum(7.,1.1*rk);W=np.exp(-(d0/s[:,None])**2)*ok[None];W[np.arange(n),np.arange(n)]*=.5;Em=np.nanmedian(E[ok]);r2=(W@np.where(ok,T,0)+Em)/(W@np.where(ok,np.nan_to_num(E),0)+Em);Ef=np.where(ok,E*np.clip(r2,.45,2.8),np.nan)
    # evidence
    w_=np.zeros((m+1,n));ib={q[1]:k for k,q in enumerate(og)}
    for x,i in enumerate(ids):
        s_,no=i.split('-')
        for n_,d,q,mm in EV.get((s_,int(no)),[]):
            if -d<25 and q in ib:w_[x,ib[q]]+=.7*min(n_,3)
        for q,k in ib.items():
            if same(ON.get((c,q)) or '',NM.get(i,'')):w_[x,k]+=1
    sc=lambda Z:float((w_*Z/np.maximum(Z.sum(1,keepdims=True),1e-9)).sum())
    pen=lambda Z:float(np.nansum(np.maximum(0,np.abs(np.log(np.maximum(Z.sum(0)+z,1)/Ef))-FREE)))
    J=lambda Z:sc(Z)-LAM*pen(Z)
    cur=C.copy();sa=nd.find_objects(A+1,max_label=n);done=set();j0=J(Z);s0,p0=sc(Z),pen(Z);log=[];more=[];ways=[];crumbs=[0]
    touch=collections.defaultdict(set)
    for O in(A,C):
        for u,v in((O[1:],O[:-1]),(O[:,1:],O[:,:-1])):
            q=(u!=v)&(u>=0)&(v>=0);key=np.unique(u[q].astype(np.int64)*n+v[q])
            for t in key:touch[t//n].add(t%n);touch[t%n].add(t//n)
    def trial(R,sc_):
        R=[k for k in R if sa[k] is not None or sc_[k] is not None]
        if not R:return None
        bx=[s for k in R for s in(sa[k],sc_[k]) if s];s=(slice(min(q[0].start for q in bx),max(q[0].stop for q in bx)),slice(min(q[1].start for q in bx),max(q[1].stop for q in bx)));lu=np.zeros(n+1,bool);lu[list(R)]=True
        aa,cc=A[s],cur[s];q=(lu[aa]|lu[cc])&(aa!=cc)&(aa>=0)&(cc>=0)   # -1 looks up the last entry, which is False
        if not q.any():return None
        mm=M[s][q];pp=P[s][q];Z2=Z+(np.bincount(mm*n+aa[q],pp,minlength=(m+1)*n)-np.bincount(mm*n+cc[q],pp,minlength=(m+1)*n)).reshape(m+1,n);return Z2,s,q
    for rnd in range(4):
        sh=lambda Z:Z/np.maximum(Z.sum(1,keepdims=True),1e-9);loss=(w_*(sh(ZA)-sh(Z))).sum(0);sc_=nd.find_objects(cur+1,max_label=n);any_=False
        for k in np.argsort(-loss)[:90]:
            if loss[k]<.08:break
            N1=[q for q in touch[k] if D[k,q]<14];S=[{k},{k}|{q for q in N1 if loss[q]>.02},{k}|set(N1),{k}|set(N1)|{r for q in N1 for r in touch[q] if D[k,r]<9}];best=None
            for R in S:
                t=trial(R,sc_)
                if t is None:continue
                j=J(t[0])
                if best is None or j>best[0]+1e-9:best=(j,R,t)
            if best and best[0]>J(Z)+.1:
                _,R,(Z2,s,q)=best;log.append((og[k][2],round(best[0]-J(Z),2),len(R)));cur[s][q]=A[s][q];Z=Zof(cur) if len(log)%8==0 else Z2;done|=set(R);any_=True;sc_=nd.find_objects(cur+1,max_label=n);loss=(w_*(sh(ZA)-sh(Z))).sum(0)
        if not any_:break
    # what lies next to a seat put back is put back as well where it makes no difference to the evidence: fewer odd corners
    for k in sorted(done):
        sc_=nd.find_objects(cur+1,max_label=n)
        for q in touch[k]:
            if q in done or D[k,q]>25:continue
            t=trial({q},sc_)
            if t is None or J(t[0])<J(Z)-.03:continue
            Z2,s,m_=t
            if not nd.binary_dilation(m_,iterations=2)[cur[s]==k].any():continue
            cur[s][m_]=A[s][m_];Z=Zof(cur);more.append(og[q][2]);sc_=nd.find_objects(cur+1,max_label=n)
    for (s_,no_),(own,discs) in PAINT.items():
        if s_!=st:continue
        k=ib[no_];ow=[ib[q] for q in own]
        for la,lo,km in discs:
            y,x=int((b['y1']-la)/b['r']),int((lo-b['x0'])/b['r']);t=int(km/ck/cl)+2;s=(slice(max(0,y-t),y+t),slice(max(0,x-t),x+t));Y,X=np.mgrid[s[0].start:s[0].start+cur[s].shape[0],s[1].start:s[1].start+cur[s].shape[1]];q=(np.hypot((X-x)*cl,Y-y)*ck<km)&np.isin(cur[s],ow);cur[s][q]=k
    # crumbs left over at the seams go to the seat around them
    ch=cur!=C
    if 1:
        bad=np.zeros_like(ch);sc_=nd.find_objects(cur+1,max_label=n)
        for k in set(np.unique(cur[nd.binary_dilation(ch,iterations=3)]))-{-1}:
            s=sc_[k];l,cc=nd.label(cur[s]==k,np.ones((3,3)))
            if cc<2:continue
            sz=np.bincount(l.ravel(),minlength=cc+1);sz[0]=0;pp=nd.sum(P[s],l,np.arange(cc+1));mx=sz.max()
            for t in np.nonzero((sz>0)&(sz<np.minimum(14/ck/ck/cl,.1*mx)))[0]:
                q=l==t
                if pp[t]<.12*pp[1:].sum() and not (A[s][q]==k).all() and nd.binary_dilation(q,iterations=2)[ch[s]].any():bad[s]|=q
        # anywhere: a small part far from its seat that the open map does not know
        for k,s in enumerate(sc_):
            if s is None:continue
            l,cc=nd.label(cur[s]==k,np.ones((3,3)))
            if cc<2:continue
            sz=np.bincount(l.ravel(),minlength=cc+1).astype(float);sz[0]=0;pp=nd.sum(P[s],l,np.arange(cc+1));mj=int(sz.argmax())
            for t in range(1,cc+1):
                q=l==t
                if t!=mj and sz[t]*ck*ck*cl<14 and sz[t]<.3*sz[mj] and pp[t]<.25*pp[1:].sum() and (A[s][q]==k).mean()<.5:bad[s]|=q;crumbs[0]+=1
        if bad.any():i=nd.distance_transform_edt(bad|(cur<0),return_distances=False,return_indices=True);cur=np.where(bad,cur[i[0],i[1]],cur)
    # two halves of one seat: a way of about two kilometres joins them
    sc_=nd.find_objects(cur+1,max_label=n)
    for k,s in enumerate(sc_):
        if s is None:continue
        l,cc=nd.label(cur[s]==k,np.ones((3,3)))
        if cc<2:continue
        sz=np.bincount(l.ravel(),minlength=cc+1).astype(float);sz[0]=0;pp=nd.sum(P[s],l,np.arange(cc+1));mj=int(sz.argmax());d,i=nd.distance_transform_edt(l!=mj,return_indices=True)
        for t in range(1,cc+1):
            if t==mj or pp[t]<.2*pp[1:].sum():continue
            q=l==t
            if (A[s][q]==k).mean()>.5:continue
            f_=np.argwhere(q);j=f_[np.argmin(d[q])];e=np.array([i[0][tuple(j)],i[1][tuple(j)]]);L_=np.hypot(*(e-j))*ck
            if L_>7:continue
            v=np.linspace(0,1,int(L_/ck)+2);W_=np.zeros(l.shape,bool);W_[np.round(j[0]+(e[0]-j[0])*v).astype(int),np.round(j[1]+(e[1]-j[1])*v).astype(int)]=True;W_=nd.distance_transform_edt(~W_)*ck<min(.9,max(.15,.15*np.sqrt(sz[t]*ck*ck*cl)));cur[s][W_&(cur[s]>=0)]=k;ways.append((og[k][2],round(float(L_),1)))
    Z=Zof(cur);b['O']=cur.astype(np.int16);pickle.dump(b,open(B+f'out12/old/{st}_o.pkl','wb'));r=np.maximum(Z.sum(0)+z,1)/Ef
    return st,'evidence',round(s0/m,3),'->',round(sc(Z)/m,3),'(open map',round(sc(ZA)/m,3),') misfit',round(p0,1),'->',round(pen(Z),1),'(open map',round(pen(ZA),1),') put back',len(log),'seats',len(done),'land %',round(100*float((cur!=C).mean()/(C>=0).mean()),2),'worst fit',[(og[k][2],round(float(r[k]),2)) for k in sorted(done,key=lambda k:-abs(np.log(r[k])) if r[k]==r[k] else 0)[:5]],log[:40],'neighbours put back',len(more),more[:12],'crumbs',crumbs[0],'joined',ways,round(time.time()-t0),'s'
if __name__=='__main__':
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,sys.argv[1:],chunksize=1):print(*x,flush=True)
