# rd2.py : seat of every place and of every grid cell, from polling stations, council areas, tehsils, neighbours and the present outline
import sys;sys.path.insert(0,".");import relab
import pickle,time,numpy as np,shapely,collections,sys,os
import scipy.sparse as sp,scipy.ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
B='./'
FINE={'dl':.0004,'ch':.0004,'ga':.0005,'py':.0005,'sk':.0006,'tr':.0006,'kl':.0008,'mz':.0008,'mn':.0008}
def ras(geoms,vals,x0,y1,r,w,h,bg=-1):
    im=Image.new('I',(w,h),bg);d=ImageDraw.Draw(im);A=shapely.area(geoms)
    for i in np.argsort(-A):
        g=geoms[i]
        if g is None or g.is_empty:continue
        for p in shapely.get_parts(g):
            if p.geom_type!='Polygon':continue
            f=lambda c:[(float(a),float(b)) for a,b in np.column_stack(((c[:,0]-x0)/r,(y1-c[:,1])/r))]
            c=f(shapely.get_coordinates(p.exterior));d.polygon(c,fill=int(vals[i]))
            for q in p.interiors:
                c=f(shapely.get_coordinates(q));
                if len(c)>3 and A[i]>0:d.polygon(c,fill=bg)
    return np.array(im,dtype=np.int32)
def near(L,bad):# fill the bad cells with the value of the nearest good one
    i=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);return L[i[0],i[1]]
ALW=None
def allow(st):
    global ALW
    if ALW is None:ALW=pickle.load(open(B+'out12/allow.pkl','rb'))
    return ALW.get(st)
def solve(st,hide=None,verbose=True,P=None):
    P=dict(dict(gp=1.6,sd=.45,ol=3 if st=='od' else 2.2 if st=='hp' else .8,nb=1.1,cp=12,kn=8,soft=.15,sp=8000,so=7,r0=.5,rp=2,dr=1),**(P or {}));t0=time.time();D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));U=D['u'];S=D['s'];ids=[s[1] for s in D['seats']];G=np.array(D['G'],dtype=object);J={j:k for k,(j,_,_) in enumerate(D['seats'])};m=len(ids);N=len(U);r=FINE.get(st,.001)
    g=shapely.make_valid(np.array(U.g.values,dtype=object));land=shapely.union_all([shapely.make_valid(q) for q in G if q is not None]);b=np.array(land.bounds);b2=shapely.total_bounds(g);x0=min(b[0],b2[0])-.03;x1=max(b[2],b2[2])+.03;y0=min(b[1],b2[1])-.03;y1=max(b[3],b2[3])+.03;w=int((x1-x0)/r)+1;h=int((y1-y0)/r)+1
    R=ras(g,np.arange(N),x0,y1,r,w,h);O=ras(np.array([shapely.make_valid(q) if q is not None else None for q in G],dtype=object),np.arange(m),x0,y1,r,w,h);tm=[round(time.time()-t0)]
    # seats keep to the districts of 2004
    AW=allow(st) if P['dr'] else None
    if AW is not None:
        dk,ci=np.unique(AW[0],return_inverse=True);assert len(ci)==N;AD=np.array([[(i not in AW[1]) or (d in AW[1][i]) for i in ids] for d in dk]);AD[~AD.any(1)]=True;AL=AD[ci]
    # stations
    x=S.x.values;y=S.y.values;j=S.j.map(J).values;wt=S.w.values.copy()
    fx=[k for k,i in enumerate(ids) if i=='sk-32'] # the monks' seat has no land of its own: its stand-in shape stays
    wt[np.isin(j,fx)]=0
    if hide is not None:wt=np.where(hide,0,wt)
    ok=wt>0;pts=shapely.points(x,y);tr=shapely.STRtree(g);a,q=tr.query(pts,predicate='intersects');un=np.full(len(S),-1);un[a]=q
    m0=np.where(un<0)[0]
    if len(m0):
        a,q=tr.query_nearest(pts[m0],max_distance=.012,all_matches=False);un[m0[a]]=q
    # a station among strangers only is a slip of the pen: it hardly counts
    kx=np.cos(np.radians((y0+y1)/2))*111.3;ky=111.3;XY=np.column_stack((x*kx,y*ky));I=np.where(ok)[0]
    if len(I)>20:
        T=cKDTree(XY[I]);d,n=T.query(XY[I],k=13);same=(j[I][n[:,1:]]==j[I][:,None]);far=d[:,1:]>1e-3;sh=(same&far).sum(1)/np.maximum(1,far.sum(1));wt[I]*=np.where(sh==0,.08,np.where(sh<.17,.45,1.0))
    else:sh=np.zeros(0)
    n_=np.bincount(j[ok],minlength=m);blind=n_<max(10,.22*np.median(n_));ins=np.zeros(m);cx=((x-x0)/r).astype(int);cy=((y1-y)/r).astype(int);good=(cx>=0)&(cx<w)&(cy>=0)&(cy<h)&ok;lab=O[cy[good],cx[good]];np.add.at(ins,j[good],lab==j[good]);rel=np.where(blind,.8,ins/np.maximum(1,n_))
    # the present outline is judged by the stations that stand among their own
    co=np.zeros(len(S),bool)
    if len(I)>20:co[I]=(sh>=.34)|(far.sum(1)<=3)
    q=good&co;nc_=np.bincount(j[q],minlength=m);ic_=np.zeros(m);np.add.at(ic_,j[q],O[cy[q],cx[q]]==j[q]);rel=np.where(~blind&(nc_>=8),ic_/np.maximum(1,nc_),rel)
    q=good&~co;q[q]=O[cy[q],cx[q]]!=j[q];wt[q]*=.35
    corr=np.zeros(len(S),np.float32);corr[good]=O[cy[good],cx[good]]==j[good];rl=np.ones(N,np.float32)
    if len(I)>20:rl=corr[I][T.query(np.column_stack((U.x.values*kx,U.y.values*ky)),k=10)[1]].mean(1)
    V=(un>=0)&(wt>0);E=sp.coo_matrix((wt[V].astype(np.float32),(un[V],j[V])),shape=(N,m),dtype=np.float32).tocsr().toarray()
    if AW is not None:E*=AL
    own=E.sum(1)
    # share of each place in the present outlines
    v=(R>=0)&(O>=0);cnt=np.bincount(R[R>=0],minlength=N).astype(float);OV=sp.coo_matrix((np.ones(v.sum(),np.float32),(R[v],O[v])),shape=(N,m),dtype=np.float32).tocsr().toarray();OV/=np.maximum(1,OV.sum(1,keepdims=True));del v
    z=np.where(OV.sum(1)==0)[0]# tiny places without a cell: by their middle
    if len(z):
        ccx=np.clip(((U.x.values[z]-x0)/r).astype(int),0,w-1);ccy=np.clip(((y1-U.y.values[z])/r).astype(int),0,h-1);l=O[ccy,ccx];OV[z[l>=0],l[l>=0]]=1
    if AW is not None:OV*=AL
    ex=U['pop'].values/1100;med=np.median(n_);want=np.minimum(med,(OV*ex[:,None]).sum(0));pf=np.clip(1-n_/np.maximum(1,.6*want),0,1).astype(np.float32);pf[blind]=1;pf[pf<.12]=0;pf[fx]=0;fk=np.where(pf>0)[0]
    if len(fk):E[:,fk]+=(OV[:,fk]*np.maximum(0,ex-own)[:,None]*.5*pf[fk][None,:]).astype(np.float32);own=E.sum(1)
    pool=lambda key:(lambda c,ix:(np.asarray(sp.csr_matrix((np.ones(N,np.float32),(ix,np.arange(N))),shape=(c,N))@E,dtype=np.float32),ix))(*(lambda u:(len(u[0]),u[1]))(np.unique(key,return_inverse=True)))
    gk=np.array([str(v) for v in U.gp2.values],dtype=str);gk=np.where((gk=='nan')|(gk=='')|(gk=='None')|(gk=='0'),np.char.add('u',np.arange(N).astype(str)),gk);GP,gi=pool(gk);SD,si=pool(np.array([str(v) for v in U.sd.values],dtype=str))
    gs=GP/np.maximum(1e-6,GP.sum(1,keepdims=True))*np.minimum(1,GP.sum(1,keepdims=True)/2);ss=SD/np.maximum(1e-6,SD.sum(1,keepdims=True));gs=gs[gi];ss=ss[si]
    # holes in the list: far fewer stations around here than people would need
    PC=np.column_stack((U.x.values*kx,U.y.values*ky));gap=np.zeros(N,np.float32)
    if len(I)>20:
        TP=cKDTree(PC);cov=np.zeros(N)
        for a in range(0,N,20000):
            q=PC[a:a+20000];ns=T.query_ball_point(q,4.,return_length=True);nb0=TP.query_ball_point(q,4.);cov[a:a+20000]=(ns+.3)/(np.array([ex[z].sum() for z in nb0])+1.)
        gap=np.clip((.5-cov/np.median(cov[ex>0]))/.3,0,1).astype(np.float32)
    # neighbours over the common border, also across a narrow river or road
    F=R.copy();e=nd.distance_transform_edt(R<0,return_distances=True,return_indices=True);nr=(R<0)&(e[0]*r*111<.6);F[nr]=R[e[1][0][nr],e[1][1][nr]];del e
    pr=[]
    for a,q in((F[:,:-1],F[:,1:]),(F[:-1],F[1:])):
        k=(a!=q)&(a>=0)&(q>=0);pr.append(np.column_stack((a[k],q[k])))
    pr=np.vstack(pr);A=sp.coo_matrix((np.ones(len(pr),np.float32),(pr[:,0],pr[:,1])),shape=(N,N)).tocsr();A=A+A.T;ln=np.asarray(A.sum(1)).ravel();An=(sp.diags(1/np.maximum(1,ln))@A).astype(np.float32).tocsr();tm.append(round(time.time()-t0))
    # what speaks for each seat
    rr=(np.clip((rel-.2)/.75,0,1)**1.5).astype(np.float32);C=(1.6*np.sqrt(np.minimum(own,3))/(own+.7)).astype(np.float32)[:,None]*E;gz=gs.sum(1);C+=np.float32(P['gp'])*gs;C+=np.float32(P['sd'])*ss*(1-.8*gap)[:,None];del gs,ss,GP,SD;C+=np.float32(P['ol'])*OV*rr[None,:]*np.maximum((np.clip((rl-.25)/.6,0,1)**1.5).astype(np.float32),gap*np.float32(1.5))[:,None]
    if blind.any():
        # people but no station: such a place belongs to one of the seats that are missing from the list
        bl=np.where(blind)[0];zero=(own<.5)&(gz<.25);C[:,bl]+=np.where(zero,.9,0).astype(np.float32)[:,None]*OV[:,bl];nb_=shapely.STRtree([G[k] for k in bl]);cand=np.where(zero&(ex>1.3))[0]
        if len(cand):
            a,q=nb_.query_nearest(shapely.points(U.x.values[cand],U.y.values[cand]),max_distance=.03,all_matches=False);C[cand[a],bl[q]]+=np.minimum(1.4,.5*ex[cand[a]])
    town=np.array([str(v)>='800000' for v in U.tv.values]);tw=E.copy();vx=[];vj=[];vw=[];VC=np.zeros((N,m),np.float32)
    # stand-in points for seats with a short list: every 450 m of their present outline where no other seat's station is near
    for k in fk:
        q=G[k];bb=q.bounds;step=.0042;gx,gy=np.meshgrid(np.arange(bb[0],bb[2],step),np.arange(bb[1],bb[3],step));c=np.column_stack((gx.ravel(),gy.ravel()));c=c[shapely.contains_xy(q,c[:,0],c[:,1])]
        if not len(c):c=np.array([[q.representative_point().x,q.representative_point().y]])
        # none where the stations of other seats already account for the people living there
        q_=good&(wt>0)&(j!=k);q_[q_]=O[cy[q_],cx[q_]]==k;fr=np.bincount(np.maximum(0,R[cy[q_],cx[q_]]),weights=(R[cy[q_],cx[q_]]>=0).astype(float),minlength=N);dr=(fr>=5)&(fr>=.3*ex*OV[:,k])&(pf[k]>=.5);aw=np.bincount(R[(O==k)&(R>=0)],minlength=N);dr&=aw<.35*aw.sum()
        if dr.any():
            u0=R[np.clip(((y1-c[:,1])/r).astype(int),0,h-1),np.clip(((c[:,0]-x0)/r).astype(int),0,w-1)];c=c[(u0<0)|~dr[np.maximum(u0,0)]]
            if not len(c):continue
        c2=c*[kx,ky]
        if len(I):nn=np.array([len(z) for z in T.query_ball_point(c2,.5)]);c,c2=c[nn<2],c2[nn<2]
        vx.append(c2);vj.append(np.full(len(c),k));vw.append(np.full(len(c),.7*pf[k]))
        u_=R[np.clip(((y1-c[:,1])/r).astype(int),0,h-1),np.clip(((c[:,0]-x0)/r).astype(int),0,w-1)];np.add.at(VC,(u_[u_>=0],k),.6*pf[k])
    if AW is not None:VC*=AL
    tw+=VC
    shr=tw/np.maximum(1e-6,tw.sum(1,keepdims=True));big=(VC>=4)|(tw>=2.5)&((shr>=.05)|(tw>=12)|(tw>=.12*np.maximum(8,n_)[None,:]));split=(town|(U['pop'].values>=P['sp'])|(own>=P['so']))&(big.sum(1)>1)
    X0=np.where(split[:,None]&big,shr,np.float32(0)).astype(np.float32);del shr;X0/=np.maximum(1e-6,X0.sum(1,keepdims=True))
    if AW is not None:C[~AL]=-6
    FO=relab.force(st,U);sq={x:k for k,x in enumerate(ids)}
    for i,q in FO.items():C[i]=0;C[i,sq[q]]=30;split[i]=False
    def run(C,it=14):
        H=C*np.float32(2.2);H-=H.max(1,keepdims=True);Q=np.exp(H,out=H);Q/=Q.sum(1,keepdims=True);Q[split]=X0[split]
        for _ in range(it):
            H=(An@Q).astype(np.float32);H*=np.float32(P['nb']);H+=C;H*=np.float32(3);H-=H.max(1,keepdims=True);Q=np.exp(H,out=H);Q/=Q.sum(1,keepdims=True);Q[split]=X0[split]
        return Q
    Q=run(C);L=Q.argmax(1)
    # islands of a seat without enough stations of their own go to the neighbours
    A2=(A>=1);nis=0;Ac=A.tocoo();lone=np.where((ln==0)|(C.max(1)<.02))[0];evd=np.where((C.max(1)>=.3)|split)[0]
    if len(lone) and len(evd):
        d_,n_n=cKDTree(np.column_stack((U.x.values[evd]*kx,U.y.values[evd]*ky))).query(np.column_stack((U.x.values[lone]*kx,U.y.values[lone]*ky)));z=ln[lone]==0;L[lone[z]]=L[evd[n_n[z]]]
    for rd in range(8):
        c=A2.tocoo();k=(L[c.row]==L[c.col])|(split[c.row]&(X0[c.row,L[c.col]]>0))|(split[c.col]&(X0[c.col,L[c.row]]>0));nc,cc=sp.csgraph.connected_components(sp.coo_matrix((np.ones(k.sum()),(c.row[k],c.col[k])),shape=(N,N)),directed=False)
        ev=E[np.arange(N),L]+.02*np.minimum(cnt,200)/200;key=cc.astype(np.int64)*m+L;uq,iv=np.unique(key,return_inverse=True);es=np.bincount(iv,weights=ev);lab_=(uq%m).astype(int);tot=np.bincount(lab_,weights=es,minlength=m);mx=np.zeros(m);np.maximum.at(mx,lab_,es);bad=(es<mx[lab_])&(es<np.maximum(3,.06*tot[lab_]))
        bu=bad[iv]&~split
        if not bu.any():break
        # such an island goes to the seat it borders on most
        k=bu[Ac.row]&(iv[Ac.row]!=iv[Ac.col]);NL=sp.coo_matrix((Ac.data[k],(iv[Ac.row[k]],L[Ac.col[k]])),shape=(len(uq),m)).tocsr()
        if AW is not None:NL=NL.multiply(AL[np.unique(iv,return_index=True)[1]]).tocsr()
        mxl=np.asarray(NL.argmax(1)).ravel();has=np.asarray(NL.max(1).todense()).ravel()>0;ch=bu&has[iv]&(mxl[iv]!=L)
        if not ch.any():break
        nis+=int(ch.sum());L[ch]=mxl[iv[ch]]
    if AW is not None:# whoever still stands on the wrong side of a district border: the nearest place of its own district decides
        z=np.where(~AL[np.arange(N),L]&~split)[0]
        for c_ in np.unique(ci[z]):
            a=z[ci[z]==c_];q=np.where((ci==c_)&AL[np.arange(N),L])[0]
            if len(q):L[a]=L[q[cKDTree(PC[q]).query(PC[a])[1]]]
    for i,q in FO.items():L[i]=sq[q]
    del C,Q,OV;tm.append(round(time.time()-t0))
    # cells
    M=np.full(R.shape,-1,np.int32);v=R>=0;M[v]=L[R[v]]
    if AW is not None:
        f=R<0;DR=ci[np.maximum(R,0)].astype(np.int32)
        if f.any():e,e2=nd.distance_transform_edt(f,return_distances=True,return_indices=True);DR[f]=DR[e2[0][f],e2[1][f]];DR[e*r*111>.35]=-1;del e,e2 # wide land without villages keeps its old lines
    def keepin(M):
        if AW is None:return M,0
        v=(M>=0)&(DR>=0);b=np.zeros(M.shape,bool);b[v]=~AD[DR[v],M[v]];n=int(b.sum())
        if not n:return M,0
        M=M.copy();fo=nd.find_objects(DR+1)
        for d in np.unique(DR[b]):
            s=fo[d];q=(DR[s]==d);g_=q&~b[s]&(M[s]>=0);t=q&b[s]
            if not g_.any():continue
            e=nd.distance_transform_edt(~g_,return_distances=False,return_indices=True);W_=M[s];W_[t]=W_[e[0][t],e[1][t]]
        return M,n
    ts=np.where(split)[0]
    if len(ts):
        px=[XY[wt>0]];pj=[j[wt>0]];pw=[wt[wt>0]];pc=[corr[wt>0]]
        px+=vx;pj+=vj;pw+=vw;pc+=[np.ones(len(v),np.float32) for v in vx]
        pv=P['cp']*np.clip((rel-P['r0'])/(.95-P['r0']),0,1)**P['rp'];pc=np.concatenate(pc);px=np.vstack(px);pj=np.concatenate(pj);pw=np.concatenate(pw);T2=cKDTree(px);sl=nd.find_objects(R+1,max_label=N)
        for u in ts:
            s=sl[u]
            if s is None:continue
            yy,xx=np.where(R[s]==u);cyx=np.column_stack(((x0+(xx+s[1].start+.5)*r)*kx,(y1-(yy+s[0].start+.5)*r)*ky));kk=min(P['kn'],len(px));d,n=T2.query(cyx,k=kk);al=np.where(big[u])[0];vote=np.zeros((len(cyx),len(al)))
            for q,l in enumerate(al):vote[:,q]=((pj[n]==l)*pw[n]/(d+P['soft'])).sum(1)
            l0=O[yy+s[0].start,xx+s[1].start];lr=pc[n].mean(1);lr=np.clip((lr-.3)/.55,0,1)**1.5
            for q,l in enumerate(al):vote[:,q]+=(l0==l)*pv[l]*lr
            none=vote.sum(1)==0;lb=al[vote.argmax(1)]
            if none.any():# far from every station of the town's own seats
                qs=np.isin(pj,al);T3=cKDTree(px[qs]);lb[none]=pj[qs][T3.query(cyx[none])[1]]
            M[yy+s[0].start,xx+s[1].start]=lb
    if blind.any():# between two seats without stations the present border stays
        z=(M>=0)&(O>=0);z[z]=blind[M[z]]&blind[O[z]]
        if FO:z&=~np.isin(R,list(FO))
        M[z]=O[z]
    # land without places (forest, river, snow): the present outline where it is reliable and borders on the same seat, else the nearest place
    un_=(M<0);e=nd.distance_transform_edt(un_,return_distances=True,return_indices=True);nx=M[e[1][0],e[1][1]];ds=e[0]*r*111;e1=e[1];del e
    k=un_&(O>=0)&(ds>.35);nr_=R[e1[0][k],e1[1][k]];k[k]=(rel[O[k]]>.82)&(rl[np.maximum(nr_,0)]>.55);del e1;M=np.where(un_,nx,M);M[k]=O[k]
    for k in fx:M[O==k]=k
    lm=ras(np.array([land],dtype=object),[1],x0,y1,r,w,h,0)>0;tm.append(round(time.time()-t0))
    M,k1=keepin(M)
    # smooth inside towns and forests, then remove crumbs
    soft=un_|np.isin(R,ts)
    for _ in range(3):
        best=np.zeros(M.shape,np.float32)-1;new=M.copy()
        # votes of the 5x5 neighbourhood, seat by seat inside its own window
        for l,s in enumerate(nd.find_objects(M+1,max_label=m)):
            if s is None:continue
            s=tuple(slice(max(0,q.start-3),q.stop+3) for q in s);c=nd.uniform_filter((M[s]==l).astype(np.float32),5)+(M[s]==l)*.06;k=c>best[s];best[s][k]=c[k];new[s][k]=l
        M=np.where(soft,new,M)
    M,k2=keepin(M)
    ew=np.zeros(M.shape,np.float32);gd=(cx>=0)&(cx<w)&(cy>=0)&(cy<h)&(wt>0)
    crumbs=0
    oa=np.bincount(O[O>=0],minlength=m)
    for _ in range(3):
        kill=np.zeros(M.shape,bool)
        for l,s in enumerate(nd.find_objects(np.where(lm,M,-1)+1,max_label=m)):
            if s is None:continue
            q=(M[s]==l)&lm[s];c,nc=nd.label(q)
            if nc<2:continue
            k=gd&(j==l);a_=np.bincount(c.ravel(),minlength=nc+1).astype(float);a_[0]=0;yy=cy[k]-s[0].start;xx=cx[k]-s[1].start;z=(yy>=0)&(xx>=0)&(yy<q.shape[0])&(xx<q.shape[1]);e_=np.bincount(c[yy[z],xx[z]],weights=wt[k][z],minlength=nc+1);e_[0]=0
            if pf[l]>0:
                o_=O[s]==l;e_=e_+pf[l]*want[l]*np.bincount(c[o_&q],minlength=nc+1)/max(1,oa[l]);e_[0]=0
            main=int(np.argmax(e_+a_*1e-7*(1 if e_.sum() else 1e7)));tot=e_.sum()
            fo=nd.find_objects(c)
            for i in range(1,nc+1):
                if i==main:continue
                if e_[i]>=max(3,.05*tot):continue
                w_=fo[i-1];w2=tuple(slice(max(0,q_.start-2),q_.stop+2) for q_ in w_);ring=nd.binary_dilation(c[w2]==i,iterations=2)&(c[w2]!=i);
                if not (lm[s][w2][ring]).any() and a_[i]*(r*111)**2>.05:continue # an island in the sea
                kill[s][w2]|=c[w2]==i;crumbs+=1
        if not kill.any():break
        M=near(M,kill)
    M=near(M,~lm&(ds>4)) if (~lm).any() and lm.any() else M
    M,k3=keepin(M)
    tm.append(round(time.time()-t0));own_=np.zeros(m);z=gd;hit=M[cy[z],cx[z]]==j[z];np.add.at(own_,j[z],hit);tot=np.bincount(j[z],minlength=m)
    res=dict(st=st,ids=ids,L=L,split=split,X0=sp.csr_matrix(X0),M=M,x0=x0,y1=y1,r=r,un=un,j=j,wt=wt,cx=cx,cy=cy,blind=blind,rel=rel,E=sp.csr_matrix(E),land=land,lm=lm,big=sp.csr_matrix(big),tw=sp.csr_matrix(tw))
    if verbose:print(st,'grid',w,h,'places',N,'islands',nis,'crumbs',crumbs,'over district lines',(k1,k2,k3),'split towns',int(split.sum()),'blind',int(blind.sum()),'short',[(ids[k],round(float(pf[k]),2)) for k in fk if not blind[k]][:14],'inside now',round(ins.sum()/max(1,n_.sum()),3),'-> new',round(own_.sum()/max(1,tot.sum()),3),'worst',[(ids[k],round(own_[k]/tot[k],2),int(tot[k])) for k in np.argsort(np.where(tot>9,own_/np.maximum(1,tot),9))[:5]],'s',tm,flush=True)
    return res
def keep(s):
    r=solve(s);r['M']=r['M'].astype(np.int16);r['lm']=np.packbits(r['lm']);pickle.dump(r,open(B+f'out12/rd/{s}_r.pkl','wb'),protocol=5)
def test(st,P=None):# hide a tenth of the good stations and see whether the map gives them their seat
    D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));S=D['s'];rng=np.random.default_rng(5);h=(rng.random(len(S))<.1)&(S.w.values>=1);r=solve(st,h,False,P);ok=h&(r['cx']>=0)&(r['cy']>=0)&(r['cy']<r['M'].shape[0])&(r['cx']<r['M'].shape[1]);new=(r['M'][r['cy'][ok],r['cx'][ok]]==r['j'][ok]).mean();old=(S.h.values[ok]==S.j.values[ok]).mean();A_=allow(st)
    if A_ is not None:
        U=D['u'];q,u=shapely.STRtree(shapely.make_valid(np.array(U.g.values,dtype=object))).query(shapely.points(S.x.values[ok],S.y.values[ok]),predicate='intersects');nm_={j:i for j,i,_ in D['seats']};g_=np.array([A_[0][b] in A_[1].get(nm_[S.j.values[ok][a]],{A_[0][b]}) for a,b in zip(q,u)]);io=np.where(ok)[0][q];tr_=(r['M'][r['cy'][io],r['cx'][io]]==r['j'][io]);print(st,'in their district',round(tr_[g_].mean(),4),int(g_.sum()),'elsewhere',int((~g_).sum()),'P',P,flush=True)
    print(st,'hidden',ok.sum(),'old outline right',round(old,3),'new',round(new,3),flush=True) if P is None else 0;return st,int(ok.sum()),old,new
if __name__=='__main__':
    from multiprocessing import Pool
    a=sys.argv[2:]
    if sys.argv[1]=='tune':
        V=[dict(kv.split('=') for kv in v.split(',')) if v!='-' else {} for v in sys.argv[3:]];V=[{k:float(x) if k!='kn' else int(x) for k,x in v.items()} for v in V];ss=a=sys.argv[2].split(',')
        with Pool(4,maxtasksperchild=1) as p:R=p.starmap(test,[(s,v) for v in V for s in ss],chunksize=1)
        for i,v in enumerate(V):q=R[i*len(ss):(i+1)*len(ss)];n=sum(x[1] for x in q);print(v,'all',round(sum(x[1]*x[3] for x in q)/n,4),{x[0]:round(float(x[3]),3) for x in q},'old',round(sum(x[1]*x[2] for x in q)/n,4) if i==0 else '')
        sys.exit()
    if sys.argv[1]=='one':
        with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:p.map(keep,a,chunksize=1)
    else:
        with Pool(int(os.environ.get('NP','4')),maxtasksperchild=1) as p:R=p.map(test,a,chunksize=1)
        n=sum(x[1] for x in R);print('all',n,sum(x[1]*x[2] for x in R)/n,sum(x[1]*x[3] for x in R)/n)
