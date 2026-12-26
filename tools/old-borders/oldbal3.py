# oldbal3.py : like oldbal.py, and the seats that the open map draws beside the place they are named after (oldsh.py) are first moved there.
# oldbal.py : the open map of the old seats draws many cities too small or a little beside their place.  Every seat whose people of 2011
# do not fit its registered voters at its last election at all is moved outward or inward until they do; its neighbours keep their own people.
# out12/old/raw/<st>_o.pkl -> out12/old/<st>_o.pkl
import pickle,sys,os,time,collections,numpy as np,shapely
import scipy.ndimage as nd
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
LO,HI,MAXW,REACH=.72,1.4,12.,14.
SKIP={('dl',69),('wb',157),('wb',199),('sk',22)}   # the name also belongs to another place
DEEP,GAIN=2.5,2.6
HOLD={('rj',11):[(29.32,73.90,10.),(29.27,73.76,9.),(29.22,73.62,9.)],('up',70):[(27.395,80.13,4.),(27.345,80.135,3.5)],('up',382):[(28.838,77.74,3.2),(28.803,77.725,2.8),(28.768,77.705,2.8)],('mp',206):[(21.939,75.14,4.),(21.895,75.075,3.2),(21.85,75.01,3.2),(21.805,74.95,3.2)]}
# seats made of several towns, and city seats whose middle is known better than the list of polling places tells: (lat, lon, km)
CORE={('up',86):[(26.880,80.918,.9)],('up',87):[(26.850,80.885,.9)],('up',85):[(26.857,80.955,.8),(26.878,80.985,.8)],('up',342):[(27.200,78.025,.8)],('up',343):[(27.190,77.980,.8)],('rj',183):[(26.296,73.018,.6)],('rj',184):[(26.312,73.046,.9)],('tr',6):[(23.852,91.283,.5)],('up',271):[(26.481,80.321,.4)],('up',272):[(26.466,80.328,.4)],('up',273):[(26.460,80.347,.4)],('up',274):[(26.437,80.378,.8)],('mh',54):[(19.02,73.035,2.2),(19.075,72.998,1.8),(19.15,72.997,1.8),(19.185,73.01,1.6),(19.29,72.86,2.6),(19.262,72.935,1.6)],('mh',53):[(19.20,72.972,1.5)],('up',380):[(29.014,77.705,1.7)],('up',381):[(28.968,77.705,1.2)],('tn',142):[(9.932,78.100,.8)],('tn',143):[(9.918,78.117,.5)],('tn',144):[(9.912,78.134,.6)],('mp',16):[(26.207,78.188,.7)],('mp',17):[(26.190,78.150,.7)],('mp',15):[(26.232,78.168,.8)],('mp',18):[(26.228,78.222,1.)],('up',227):[(25.338,82.995,.6)],('up',226):[(25.306,83.006,.4)],('up',225):[(25.288,82.975,.6)],('ka',80):[(12.968,77.540,.8)],('rj',42):[(26.912,75.832,.4)],('rj',44):[(26.932,75.785,.5)],('mh',22):[(18.959,72.820,.3)],('mh',23):[(18.955,72.815,.3)],('mh',25):[(18.985,72.831,.4)],('mh',26):[(18.967,72.832,.4)],('mh',27):[(18.967,72.845,.4)],
('mh',28):[(18.998,72.840,.4)],('mh',29):[(19.000,72.856,.4)],('mh',30):[(19.008,72.818,.5)],('mh',31):[(19.013,72.848,.3)],('mh',32):[(19.021,72.838,.4)],('mh',33):[(19.031,72.863,.6)],('mh',34):[(19.040,72.841,.4)],('mh',35):[(19.043,72.854,.4)],('mh',36):[(19.060,72.831,.6)],('mh',37):[(19.061,72.847,.4)],
('mh',38):[(19.100,72.844,.6)],('mh',39):[(19.131,72.832,.7)],('mh',40):[(19.081,72.853,.6)],('mh',41):[(19.116,72.873,.8)],('mh',42):[(19.162,72.852,1.25)],('mh',43):[(19.188,72.843,.9),(19.183,72.868,.6)],('mh',44):[(19.208,72.851,.7)],('mh',45):[(19.234,72.856,.8)],('mh',46):[(19.043,72.925,.8)],('mh',47):[(19.058,72.898,.6)],
('mh',48):[(19.062,72.879,.4)],('mh',49):[(19.083,72.883,.6)],('mh',50):[(19.088,72.909,.6)],('mh',51):[(19.145,72.938,.7)],('mh',52):[(19.173,72.955,.7)]}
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
    T0=np.bincount(o2[land],Q[land],minlength=n)+z;E=np.array([e.get(g[1],np.nan) for g in o['og']],float);good=(T0>500)&(E>0);kd=pickle.load(open(B+'out12/old/shift.pkl','rb'))[st][1];good&=(kd<2);m=np.median(T0[good]/E[good]);E*=m
    here=np.bincount(o2[land],minlength=n)>0
    V,kind,AN,HP,A1,T1=pickle.load(open(B+'out12/old/shift.pkl','rb'))[st];V=V.copy()
    for k,q in enumerate(o['og']):
        if (st,q[1]) in SKIP or (st,q[1]) in HOLD or not here[k]:V[k]=0;AN.pop(k,None)
        if (st,q[1]) in CORE:V[k]=1,0
    mvd=np.hypot(V[:,0],V[:,1])>0;V=np.round(V/f).astype(int)
    def shifted(k):
        c=CORE.get((st,o['og'][k][1]));Yk=np.arange(h2)[:,None]*ck;Xk=np.arange(w2)[None]*ck
        if c is None and k in AN:      # a seat in a town: around the middle of the place itself, not the shape of the open map
            x,y=AN[k][0]/f*ck,AN[k][1]/f*ck;D_=np.hypot(Xk-x,Yk-y)
            if Q[D_<4].sum()>.5*np.nan_to_num(E[k],nan=1e9):return (D_<.6)&land
        if c is not None:
            q=np.zeros_like(land)
            for a,b,rr in c:q|=np.hypot(Xk-(b-o['x0'])/o['r']/f*ck,Yk-(o['y1']-a)/o['r']/f*ck)<rr
            return q&land
        q=o2==k;yy,xx=np.nonzero(q);yy=yy+V[k,1];xx=xx+V[k,0];g=(yy>=0)&(xx>=0)&(yy<h2)&(xx<w2);q=np.zeros_like(q);q[yy[g],xx[g]]=True;return q&land
    # people per voter differ from place to place (cities grew faster): the measure is that of the seats around
    yy,xx=np.nonzero(land);c_=np.maximum(np.bincount(o2[land],minlength=n),1);cx=np.bincount(o2[land],xx,minlength=n)/c_*ck;cy_=np.bincount(o2[land],yy,minlength=n)/c_*ck;rk=np.sqrt(c_/np.pi)*ck
    tak=[]
    Eb=E.copy()
    for pas in(0,1):
        E=Eb.copy()
        # the voters of a seat that moves are counted at its new place, the people of its old shape stay where they are
        nx,ny,nr=cx+V[:,0]*ck,cy_+V[:,1]*ck,rk.copy()
        for k in np.nonzero(mvd)[0]:
            c=CORE.get((st,o['og'][k][1]))
            if c:nx[k]=np.mean([(b-o['x0'])/o['r']/f*ck for a,b,_ in c]);ny[k]=np.mean([(o['y1']-a)/o['r']/f*ck for a,b,_ in c]);nr[k]=2.
            elif k in AN:
                x,y=AN[k][0]/f*ck,AN[k][1]/f*ck;m_=np.hypot(xx*ck-x,yy*ck-y)<4
                if Q[yy[m_],xx[m_]].sum()>.4*np.nan_to_num(E[k],nan=1e9):nx[k],ny[k],nr[k]=x,y,2.
        ok_=here&(E>0)&((T0>500)|mvd);sc_=np.maximum(7.,1.1*nr)[:,None];W1=np.exp(-(np.maximum(0,np.hypot(nx[:,None]-cx[None],ny[:,None]-cy_[None])-.6*(nr[:,None]+rk[None]))/sc_)**2)*ok_[None];W2_=np.exp(-(np.maximum(0,np.hypot(nx[:,None]-nx[None],ny[:,None]-ny[None])-.6*(nr[:,None]+nr[None]))/sc_)**2)*ok_[None]
        # a seat's own people count only half in its measure, and one ordinary seat of the state is always part of it: else a large rural seat would only be compared with itself
        for w_ in(W1,W2_):w_[np.arange(n),np.arange(n)]*=.5
        Em=float(np.nanmedian(E[ok_]));num=W1@np.where(ok_,T0,0)+Em;den=W2_@np.where(ok_,np.nan_to_num(E),0)+Em;rho=np.where(den>0,num/np.maximum(den,1),1);tot=np.clip(rho,.45,2.8);E=E*tot;E[(T0<500)&~mvd]=np.nan
        if pas:break
        r_=np.where(E>0,T0/E,1.);yk,xk=np.nonzero(land&(Q>0));qk=Q[yk,xk]
        for k,(x,y) in A1.items():
            if mvd[k] or not here[k] or (st,o['og'][k][1]) in SKIP or (st,o['og'][k][1]) in HOLD or not E[k]>0 or LO<=r_[k]<=HI:continue
            if qk[np.hypot(xk*ck-x/f*ck,yk*ck-y/f*ck)<4].sum()>.6*E[k]:mvd[k]=True;AN[k]=(x,y);tak.append(o['og'][k][2])
    # a town that gives a seat its name lies in it, at least with its middle
    TH={};yk,xk=np.nonzero(land&(Q>0));qk=Q[yk,xk];ok_k=o2[yk,xk]
    import re
    name=lambda k:o['og'][k][2].lower();far_=re.compile('muf+as+il|mofus|rural|dehat|gramin')
    same_=lambda k:[q for q in T1 if q!=k and here[q] and np.hypot(T1[q][0]-T1[k][0],T1[q][1]-T1[k][1])/f*ck<1.5 and not far_.search(name(q))]
    for k,(x,y) in T1.items():
        # two seats named after one town: it belongs to the one called town or city, or to neither for certain
        if far_.search(name(k)) or same_(k) and not re.search('town|city|urban',name(k)):continue
        if not here[k] or not E[k]>0 or (st,o['og'][k][1]) in SKIP or (st,o['og'][k][1]) in CORE or (st,o['og'][k][1]) in HOLD:continue
        x,y=x/f,y/f
        if not mvd[k]:
            a,b=np.nonzero(o2==k)
            if np.hypot(a-y,b-x).min()*ck>15:continue
        dk=np.hypot(xk-x,yk-y)*ck;rr=next((rr for rr in(4.5,4.,3.5,3.,2.5,2.,1.5,1.) if qk[dk<rr].sum()<=.5*E[k]),.7)
        if rr<2:rr=max([rr]+[v for v in(1.5,2.) if qk[dk<v].sum()<=.85*E[k]])
        # as much of the town as the seat has room for
        if not mvd[k]:rr=max([rr]+[v for v in(1.5,2.,2.5,3.,3.5,4.,4.5,5.,5.5,6.) if T0[k]+qk[(dk<v)&(ok_k!=k)].sum()<=1.08*E[k]])
        # and a way from the town to the rest of its seat, where the two do not touch
        way=None
        if not mvd[k]:
            l_,c_n=nd.label(o2==k,np.ones((3,3)));z_=np.bincount(l_.ravel(),minlength=c_n+1);z_[0]=0;a,b=np.nonzero(np.isin(l_,np.nonzero(z_>.3*z_.max())[0]));j=int(np.argmin(np.hypot(a-y,b-x)));way=(float(b[j]),float(a[j]))
        TH[k]=(x,y,rr,way)
    R0=np.where(E>0,T0/E,1.);R0[~here]=1;SM={k:shifted(k) for k in np.nonzero(mvd)[0]}
    for k in list(SM):
        if not SM[k].any():print(st,o['og'][k],'has no land there');mvd[k]=False;del SM[k]
    off=here&((R0<LO)|(R0>HI)|mvd);A_=np.isin(o2,np.nonzero(off)[0])
    for q_ in SM.values():A_|=q_
    for (s_,no_),c in HOLD.items():
        if s_==st:
            for a_,b_,rr in c:A_|=(np.hypot(np.arange(h2)[:,None]-(o['y1']-a_)/o['r']/f,np.arange(w2)[None]-(b_-o['x0'])/o['r']/f)*ck<rr)&land
    gy,gx=np.arange(h2)[:,None],np.arange(w2)[None];out_=[]
    def town(k,Y,X):
        # the middle of the town and the way to its seat (at least 1.6 km wide)
        x,y,rr,way=TH[k];c=np.hypot(Y-y,X-x)*ck<rr;own_=None
        for q,(a,b,*_) in TH.items():
            if q!=k and np.hypot(a-x,b-y)*ck<14:own_=(np.hypot(Y-y,X-x)<=np.hypot(Y-b,X-a)) if own_ is None else own_&(np.hypot(Y-y,X-x)<=np.hypot(Y-b,X-a))
        if way is not None:
            dx,dy=way[0]-x,way[1]-y;L2=dx*dx+dy*dy
            if L2>1:t_=np.clip(((X-x)*dx+(Y-y)*dy)/L2,0,1.02);c=c|(np.hypot(X-x-t_*dx,Y-y-t_*dy)*ck<min(rr,.9))
        return c if own_ is None else c&own_
    for k in TH:
        c=town(k,gy,gx)&land
        if (o2[c]!=k).mean()>.12:A_|=c;out_.append((k,round(float((o2[c]!=k).mean()),2)))
    near=nd.distance_transform_edt(~A_)*ck<REACH if A_.any() else np.zeros_like(land);AM=np.zeros_like(land)
    for q_ in SM.values():AM|=q_
    dm=nd.distance_transform_edt(~AM)*ck if SM else np.full(land.shape,1e9);use=np.unique(np.r_[o2[near&land],list(SM),[k for k,_ in out_]].astype(int))
    cell,seat,dist=[],[],[];sl=nd.find_objects(o2+1);pad=int(REACH/ck)+1
    for k in use:
        if k in SM:src=SM[k];s=nd.find_objects(src.astype(np.int8))[0]
        else:src=None;s=sl[k]
        pd=int(48/ck) if (st,o['og'][k][1]) in HOLD else pad+(int(12/ck) if k in TH else 0);s=tuple(slice(max(0,a.start-pd),min(L,a.stop+pd)) for a,L in zip(s,o2.shape));c=np.pad(o2[s]==k if src is None else src[s],1);d=(nd.distance_transform_edt(~c)-nd.distance_transform_edt(c))[1:-1,1:-1]*ck;d+=np.where(d>0,-ck/2,ck/2)
        if src is not None:d=np.maximum(d,-DEEP)-GAIN
        elif (dm[s]<REACH)[c[1:-1,1:-1]].any():d=np.maximum(d,-DEEP)
        if (st,o['og'][k][1]) in HOLD:
            Yk,Xk=np.ogrid[:d.shape[0],:d.shape[1]]
            for a_,b_,rr in HOLD[st,o['og'][k][1]]:d=np.where(np.hypot(Yk+s[0].start-(o['y1']-a_)/o['r']/f,Xk+s[1].start-(b_-o['x0'])/o['r']/f)*ck<rr,-30.,d)
        if k in TH:
            Yk,Xk=np.ogrid[:d.shape[0],:d.shape[1]];d=np.where(town(k,Yk+s[0].start,Xk+s[1].start),-30.,d)
        # the middle of the place a seat is named after stays with it
        for x,y in ([AN[k]] if k in AN and k in SM else []) + (HP.get(k,[]) if k not in SM else []):
            a_,b_=y/f-s[0].start,x/f-s[1].start
            if -40<a_<d.shape[0]+40 and -40<b_<d.shape[1]+40:Yk,Xk=np.ogrid[:d.shape[0],:d.shape[1]];d=np.where(np.hypot(Yk-a_,Xk-b_)*ck<(1.6 if k in SM and Q[land].size and (SM[k].sum()*ck*ck>12) else .7),-30.,d)
        g=land[s]&(d<REACH)&near[s];yy,xx=np.nonzero(g)
        cell.append(((yy+s[0].start)*w2+xx+s[1].start).astype(np.int32));seat.append(np.full(len(yy),k,np.int16));dist.append(d[g].astype(np.float32))
    if not len(use):return st,'nothing to move'
    cell=np.concatenate(cell);seat=np.concatenate(seat);dist=np.concatenate(dist);i=np.argsort(cell,kind='stable');cell,seat,dist=cell[i],seat[i],dist[i];st0=np.nonzero(np.r_[True,cell[1:]!=cell[:-1]])[0];cnt=np.diff(np.r_[st0,len(cell)]);uc=cell[st0];q=Q.ravel()[uc];base=T0-np.bincount(o2.ravel()[uc],q,minlength=n)
    W=np.zeros(n);move=np.zeros(n,bool);move[use]=True;A0=np.bincount(o2[land],minlength=n)
    def assign(W,two=False):
        v=dist-W[seat];mn=np.minimum.reduceat(v,st0);hit=v<=np.repeat(mn,cnt)+1e-6;j=np.nonzero(hit)[0];g=np.searchsorted(st0,j,side='right')-1;first=np.r_[True,g[1:]!=g[:-1]];j=j[first];a=seat[j]
        if not two:return a
        v[j]=1e9;m2=np.minimum.reduceat(v,st0);j2=np.nonzero(v<=np.repeat(m2,cnt)+1e-6)[0];g=np.searchsorted(st0,j2,side='right')-1;j2=j2[np.r_[True,g[1:]!=g[:-1]]];return a,seat[j2],m2-mn,mn
    # least movement of people that brings every seat into its range (semi-discrete transport; W is the shift of each seat's edge in km, at most MAXW)
    E0=np.where(E>0,E,1.);bad0=(R0<LO)|(R0>HI);lo=np.where(E>0,np.where(mvd,.85,np.where(bad0,LO,np.maximum(LO,R0*.87))),0)*E0;hi=np.where(E>0,np.where(mvd,1.18,np.where(bad0,HI,np.minimum(HI,R0*1.15))),1e6)*E0;pop=float(q.sum())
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
            if not b.any() or since>12:break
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
        sz=np.bincount(l.ravel(),minlength=c+1)[1:]*ck*ck;pp=nd.sum(Q[s],l,np.arange(1,c+1))
        for j in range(c):
            if sz[j]<min(14.,.1*sz.max()) and pp[j]<.25*max(pp.sum(),1) and not(k in TH and 0<=int(TH[k][1])-s[0].start<l.shape[0] and 0<=int(TH[k][0])-s[1].start<l.shape[1] and l[int(TH[k][1])-s[0].start,int(TH[k][0])-s[1].start]==j+1):bad[s]|=(l==j+1)&ch[s]
    for k in use:
        s=sl[k] if k<len(sl) else None
        if s is None:continue
        l,c=nd.label(n2[s]==k,np.ones((3,3)))
        if c<2:continue
        z_=np.bincount(l.ravel(),minlength=c+1);z_[0]=0;mj=int(z_.argmax());l0,_=nd.label(o2[s]==k,np.ones((3,3)));pp=nd.sum(Q[s],l,np.arange(0,c+1));t0_=np.bincount(l0[l==mj]);t0_[0]=0
        if not t0_.any():continue
        m0=int(t0_.argmax())
        for j in range(1,c+1):
            if j!=mj and z_[j]<.3*z_[mj] and pp[j]<.12*max(pp.sum(),1) and (l0[l==j]==m0).mean()>.8 and not(k in TH and 0<=int(TH[k][1])-s[0].start<l.shape[0] and 0<=int(TH[k][0])-s[1].start<l.shape[1] and l[int(TH[k][1])-s[0].start,int(TH[k][0])-s[1].start]==j):bad[s]|=l==j
    lo_=land&np.isin(o2,np.nonzero(mvd)[0]);lo_.ravel()[uc]=False;bad|=lo_
    if bad.any():
        i=nd.distance_transform_edt(bad|(n2<0),return_distances=False,return_indices=True);n3=n2[i[0],i[1]];n2=np.where(bad,n3,n2);ch=n2!=o2
    big=np.repeat(np.repeat(np.where(ch,n2,-1),f,0),f,1)[:h,:w];N=np.where((big>=0)&(O>=0),big,O);T1=np.bincount(n2[land],Q[land],minlength=n)+z;R1=np.where(E>0,T1/E,1.)
    lost=[o['og'][k][2] for k in TH if 0<=int(TH[k][1])<h2 and 0<=int(TH[k][0])<w2 and n2[int(TH[k][1]),int(TH[k][0])]!=k]
    gone=[o['og'][k][1:] for k in range(n) if here[k] and not (N==k).any()];o['O']=N.astype(np.int16);pickle.dump(o,open(B+f'out12/old/{st}_o.pkl','wb'));q_=lambda R:[round(100*float(np.mean((np.abs(np.log(np.maximum(R[good&here],1e-3)))<np.log(1+t))))) for t in(.1,.25,.5,1)]
    left=[(o['og'][k][2],round(float(W[k]),1),round(float(R0[k]),2),round(float(R1[k]),2)) for k in range(n) if here[k] and E[k]>0 and not .5<R1[k]<2]
    return st,'seats',n,'moved',int(mvd.sum()),'of them around their place',len(tak),tak,'towns given to their seat',len(out_),[o['og'][k][2] for k,_ in out_],'town outside',lost,'off',int(off.sum()),'->',int((here&(E>0)&((R1<LO*.97)|(R1>HI*1.03))).sum()),'within 10/25/50/100%',q_(R0),'->',q_(R1),'steps',it,rounds,'land moved %',round(100*float(ch.sum()/land.sum()),1),'largest shift km',round(float(np.abs(W).max()),1),'vanished',gone,'still far',left[:9],round(time.time()-t0),'s'
if __name__=='__main__':
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,sys.argv[1:],chunksize=1):print(*x,flush=True)
