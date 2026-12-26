# oldbal.py : the open map of the old seats draws many cities too small or a little beside their place.  Every seat whose people of 2011
# do not fit its registered voters at its last election at all is moved outward or inward until they do; its neighbours keep their own people.
# out12/old/raw/<st>_o.pkl -> out12/old/<st>_o.pkl
import pickle,sys,os,time,collections,numpy as np,shapely
import scipy.ndimage as nd
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
LO,HI,MAXW,REACH=.72,1.4,12.,14.
def popgrid(st,o):
    import rd2,pandas as pd,relab
    M=o['M'].astype(np.int32);h,w=M.shape;ids=o['ids'];D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));U=D['u'];N=len(U);lm=np.unpackbits(o['lm'])[:h*w].reshape(h,w)>0
    PT=pickle.load(open(B+'out12/pt13.pkl','rb'));C=pd.read_pickle(B+'out/cen.pkl');C=C[~C.index.duplicated()];K=C.kp.fillna(0).to_dict();K.update(relab.PEOPLE)
    g=shapely.make_valid(np.array(U.g.values,dtype=object));R=rd2.ras(g,np.arange(N),o['x0'],o['y1'],o['r'],w,h);R[~lm|(M<0)]=-1
    r=R.ravel();od=np.argsort(r,kind='stable');s0=np.searchsorted(r[od],np.arange(N+1));Mf=M.ravel();P=np.zeros(h*w,np.float32);P2=P.reshape(h,w);sg=.55/(o['r']*111.2)
    S=D['s'];st_=collections.defaultdict(list);ix={i:k for k,i in enumerate(ids)}
    if len(S):
        x=((S.x.values-o['x0'])/o['r']).astype(int);y=((o['y1']-S.y.values)/o['r']).astype(int);ok=(x>=0)&(y>=0)&(x<w)&(y<h);x,y,=x[ok],y[ok];f=y*w+x
        for a,b,c in zip(r[f],Mf[f],f):
            if a>=0 and b>=0:st_[a,b].append(c)
    tv,_=relab.codes(st,U.tv.values,U.x.values,U.y.values);rows=collections.defaultdict(list)
    for u in range(N):rows[tv[u]].append(u)
    for q,us in rows.items():
        k=K.get(q,0)
        if not k:continue
        for i,wt in PT.get(q,[]):
            b=ix.get(i)
            if b is None:continue
            c=[]
            if q>='800000' or k>9000:c=[z for u in us for z in st_.get((u,b),[])]
            if len(c)>=3:
                # a polling place stands for the streets around it, not for one point
                c=np.array(c);y_,x_=c//w,c%w;p=int(np.ceil(2.6*sg));y0,y1,x0,x1=max(0,y_.min()-p),min(h,y_.max()+p+1),max(0,x_.min()-p),min(w,x_.max()+p+1);F=np.zeros((y1-y0,x1-x0),np.float32);np.add.at(F,(y_-y0,x_-x0),1);F=nd.gaussian_filter(F,sg)*(np.isin(R[y0:y1,x0:x1],us)&(M[y0:y1,x0:x1]==b));t=F.sum()
                if t>0:P2[y0:y1,x0:x1]+=F*(k*wt/t);continue
            if len(c)<3:
                c=np.concatenate([od[s0[u]:s0[u+1]] for u in us]);f=Mf[c]==b
                if f.any():c=c[f]
                if not len(c):
                    u=us[0];x_,y_=int((U.x.values[u]-o['x0'])/o['r']),int((o['y1']-U.y.values[u])/o['r'])
                    if not(0<=x_<w and 0<=y_<h):continue
                    c=np.array([y_*w+x_])
            c=np.asarray(c);np.add.at(P,c,np.float32(k*wt/len(c)))
    np.save(B+f'out12/old/{st}_p.npy',P2);return P2
def one(st):
    from oldperm import voters
    from old3 import CODE
    t0=time.time();o=pickle.load(open(B+f'out12/old/raw/{st}_o.pkl','rb'));O=o['O'].astype(np.int32);h,w=O.shape;n=len(o['og']);P=np.load(B+f'out12/old/{st}_p.npy') if os.path.exists(B+f'out12/old/{st}_p.npy') else popgrid(st,o);e=voters(CODE[st])
    if st in('ap','ts'):# seats lying in both of today's states: people of the other part come from there
        z=pickle.load(open(B+f"out12/old/{'ts' if st=='ap' else 'ap'}_z.pkl",'rb'))[0].sum(0)
    else:z=np.zeros(n)
    f=2 if o['r']>.0009 else 1;h2,w2=(h+f-1)//f,(w+f-1)//f;Q=np.zeros((h2*f,w2*f),np.float32);Q[:h,:w]=P;Q=Q.reshape(h2,f,w2,f).sum((1,3));o2=O[::f,::f];cy=o['y1']-o['r']*h/2;ck=o['r']*f*111.2*np.sqrt(np.cos(np.radians(cy)));land=o2>=0
    # people that fell on a cell without a seat at this step
    miss=(Q>0)&~land
    if miss.any():
        i=nd.distance_transform_edt(~land,return_distances=False,return_indices=True);yy,xx=np.nonzero(miss);np.add.at(Q,(i[0][yy,xx],i[1][yy,xx]),Q[yy,xx]);Q[miss]=0
    T0=np.bincount(o2[land],Q[land],minlength=n)+z;E=np.array([e.get(g[1],np.nan) for g in o['og']],float);good=(T0>500)&(E>0);m=np.median(T0[good]/E[good]);E*=m
    here=np.bincount(o2[land],minlength=n)>0
    # people per voter differ from place to place (cities grew faster): the measure is that of the seats around
    yy,xx=np.nonzero(land);c_=np.maximum(np.bincount(o2[land],minlength=n),1);cx=np.bincount(o2[land],xx,minlength=n)/c_*ck;cy_=np.bincount(o2[land],yy,minlength=n)/c_*ck;rk=np.sqrt(c_/np.pi)*ck;D=np.hypot(cx[:,None]-cx[None],cy_[:,None]-cy_[None]);D=np.maximum(0,D-.6*(rk[:,None]+rk[None]));w_=np.exp(-(D/7.)**2)*(good&here)[None];num=w_@np.where(good,T0,0);den=w_@np.where(good,np.nan_to_num(E),0);rho=np.where(den>0,num/np.maximum(den,1),1);tot=np.clip(rho,.45,2.8);E=E*tot;E[T0<500]=np.nan
    R0=np.where(E>0,T0/E,1.);R0[~here]=1;off=here&((R0<LO)|(R0>HI));near=nd.distance_transform_edt(~np.isin(o2,np.nonzero(off)[0]))*ck<REACH if off.any() else np.zeros_like(land);use=np.unique(o2[near&land])
    cell,seat,dist=[],[],[];sl=nd.find_objects(o2+1);pad=int(REACH/ck)+1
    for k in use:
        s=sl[k];s=tuple(slice(max(0,a.start-pad),min(L,a.stop+pad)) for a,L in zip(s,o2.shape));c=np.pad(o2[s]==k,1);d=(nd.distance_transform_edt(~c)-nd.distance_transform_edt(c))[1:-1,1:-1]*ck;d+=np.where(d>0,-ck/2,ck/2);g=land[s]&(d<REACH)&near[s];yy,xx=np.nonzero(g);cell.append(((yy+s[0].start)*w2+xx+s[1].start).astype(np.int32));seat.append(np.full(len(yy),k,np.int16));dist.append(d[g].astype(np.float32))
    if not len(use):return st,'nothing to move'
    cell=np.concatenate(cell);seat=np.concatenate(seat);dist=np.concatenate(dist);i=np.argsort(cell,kind='stable');cell,seat,dist=cell[i],seat[i],dist[i];st0=np.nonzero(np.r_[True,cell[1:]!=cell[:-1]])[0];cnt=np.diff(np.r_[st0,len(cell)]);uc=cell[st0];q=Q.ravel()[uc];base=T0-np.bincount(o2.ravel()[uc],q,minlength=n)
    W=np.zeros(n);move=np.zeros(n,bool);move[use]=True;A0=np.bincount(o2[land],minlength=n)
    def assign(W,two=False):
        v=dist-W[seat];mn=np.minimum.reduceat(v,st0);hit=v<=np.repeat(mn,cnt)+1e-6;j=np.nonzero(hit)[0];g=np.searchsorted(st0,j,side='right')-1;first=np.r_[True,g[1:]!=g[:-1]];j=j[first];a=seat[j]
        if not two:return a
        v[j]=1e9;m2=np.minimum.reduceat(v,st0);j2=np.nonzero(v<=np.repeat(m2,cnt)+1e-6)[0];g=np.searchsorted(st0,j2,side='right')-1;j2=j2[np.r_[True,g[1:]!=g[:-1]]];return a,seat[j2],m2-mn,mn
    # least movement of people that brings every seat into its range (semi-discrete transport; W is the shift of each seat's edge in km, at most MAXW)
    E0=np.where(E>0,E,1.);lo=np.where(E>0,np.where(R0<LO,LO,np.maximum(LO,R0*.87)),0)*E0;hi=np.where(E>0,np.where(R0>HI,HI,np.minimum(HI,R0*1.15)),1e6)*E0;pop=float(q.sum())
    val=lambda W,mn:float((q*mn).sum()+(base*0).sum()+np.where(W>0,(lo-base)*W,(hi-base)*W).sum())
    a,k2,gap,mn=assign(W,True);cur=val(W,mn);mu=.02;dl=.8
    for it in range(60):
        T=base+np.bincount(a,q,minlength=n);g=np.where((W>0)|((W==0)&(T<lo)),lo-T,np.where((W<0)|((W==0)&(T>hi)),hi-T,0));g[~move]=0;g=np.where((W>=MAXW)&(g>0)|(W<=-MAXW)&(g<0),0,g);act=np.nonzero((g!=0)|((W!=0)&(np.abs(W)<MAXW)))[0]
        if not len(act) or np.abs(g).sum()<.0004*pop:break
        nb=(gap<dl)&(q>0);Lp=np.zeros((n,n));np.add.at(Lp,(a[nb],k2[nb]),q[nb]/dl);Lp=(Lp+Lp.T)/2;Lp=np.diag(Lp.sum(1))-Lp;H=Lp[np.ix_(act,act)];H[np.arange(len(act)),np.arange(len(act))]+=mu*E0[act]+200;dW=np.zeros(n);dW[act]=np.clip(np.linalg.solve(H,g[act]),-3,3);t=1.;ok=False
        while t>.02:
            W2=np.clip(W+t*dW,-MAXW,MAXW);W2[(W*W2)<0]=0;a_,k_,g_,m_=assign(W2,True);c2=val(W2,m_)
            if c2>cur+1e-6*abs(cur)*0+1:ok=True;break
            t/=2.2
        if not ok:
            if dl>.3:dl/=2;mu*=2;continue
            break
        W,a,k2,gap,mn,cur=W2,a_,k_,g_,m_,c2
    # where many people live at one point the step above can get stuck: every seat in turn takes or gives exactly what it needs
    T=base+np.bincount(a,q,minlength=n);bad_=lambda T:move&(E>0)&((T<lo*.985)|(T>hi*1.015));rounds=0
    if bad_(T).any():
        ek=[None]*n;so=np.argsort(seat,kind='stable');sb=np.searchsorted(seat[so],np.arange(n+1));ci=np.repeat(np.arange(len(st0)),cnt);W=np.clip(W,-MAXW,MAXW);best=(np.abs(np.log(np.clip(T/E0,1e-3,1e3)))[bad_(T)].sum(),W.copy());since=0
        W=np.where(W<0,0,W) if (W[move]<-6).mean()>.3 else W
        for rounds in range(90):
            v=dist-W[seat];a=assign(W);T=base+np.bincount(a,q,minlength=n);b=bad_(T);sc=np.abs(np.log(np.clip(T/E0,1e-3,1e3)))[b].sum()
            if sc<best[0]-1e-3:best=(sc,W.copy());since=0
            else:since+=1
            if not b.any() or since>25:break
            K=[k for k in np.argsort(-np.where(E>0,np.abs(np.log(np.clip(T/E0,1e-3,1e3))),0)) if move[k] and E[k]>0 and (b[k] or W[k]!=0)]
            for k in K:
                e=so[sb[k]:sb[k+1]]
                if not len(e):continue
                c=ci[e];v[e]=1e9;o_=np.minimum.reduceat(v,st0)[c];need=dist[e]-o_;j=np.argsort(need,kind='stable');cum=base[k]+np.cumsum(q[c][j]);now_=base[k]+q[c][need<W[k]].sum()
                pos=lambda t:float(need[j[min(len(j)-1,max(0,np.searchsorted(cum,t)))]])
                if now_<lo[k]:wn_=pos(lo[k])+.05
                elif now_>hi[k]:wn_=pos(hi[k])-.05
                elif W[k]>0:wn_=max(0.,min(W[k],pos(lo[k])+.05))
                elif W[k]<0:wn_=min(0.,max(W[k],pos(hi[k])-.05))
                else:wn_=0.
                W[k]=np.clip(wn_,-MAXW,MAXW);v[e]=dist[e]-W[k]
        W=best[1]
    W[np.abs(W)<.12]=0;a=assign(W);n2=o2.copy().ravel();n2[uc]=a;n2=n2.reshape(o2.shape);ch=n2!=o2
    # crumbs that lie apart from their seat go to the seat around them
    sl=nd.find_objects(n2+1);bad=np.zeros_like(ch)
    for k in use:
        s=sl[k] if k<len(sl) else None
        if s is None:continue
        l,c=nd.label(n2[s]==k,np.ones((3,3)))
        if c<2:continue
        sz=np.bincount(l.ravel())[1:]*ck*ck;pp=nd.sum(Q[s],l,np.arange(1,c+1))
        for j in range(c):
            if sz[j]<min(14.,.1*sz.max()) and pp[j]<.25*max(pp.sum(),1):bad[s]|=(l==j+1)&ch[s]
    if bad.any():
        i=nd.distance_transform_edt(bad|(n2<0),return_distances=False,return_indices=True);n3=n2[i[0],i[1]];n2=np.where(bad,n3,n2);ch=n2!=o2
    big=np.repeat(np.repeat(np.where(ch,n2,-1),f,0),f,1)[:h,:w];N=np.where((big>=0)&(O>=0),big,O);T1=np.bincount(n2[land],Q[land],minlength=n)+z;R1=np.where(E>0,T1/E,1.)
    gone=[o['og'][k][1:] for k in range(n) if here[k] and not (N==k).any()];o['O']=N.astype(np.int16);pickle.dump(o,open(B+f'out12/old/{st}_o.pkl','wb'));q_=lambda R:[round(100*float(np.mean((np.abs(np.log(np.maximum(R[good&here],1e-3)))<np.log(1+t))))) for t in(.1,.25,.5,1)]
    left=[(o['og'][k][2],round(float(W[k]),1),round(float(R0[k]),2),round(float(R1[k]),2)) for k in range(n) if here[k] and E[k]>0 and not .5<R1[k]<2]
    return st,'seats',n,'off',int(off.sum()),'->',int((here&(E>0)&((R1<LO*.97)|(R1>HI*1.03))).sum()),'within 10/25/50/100%',q_(R0),'->',q_(R1),'steps',it,rounds,'land moved %',round(100*float(ch.sum()/land.sum()),1),'largest shift km',round(float(np.abs(W).max()),1),'vanished',gone,'still far',left[:9],round(time.time()-t0),'s'
if __name__=='__main__':
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,sys.argv[1:],chunksize=1):print(*x,flush=True)
