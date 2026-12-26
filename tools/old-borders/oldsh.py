# oldsh.py : which old seats does the open map draw beside the place they are named after, and how far must they move?  -> out12/old/shift.pkl
import pickle,sys,re,os,collections,time,numpy as np
import scipy.ndimage as nd
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
from same12 import same,key
R=pickle.load(open(B+'out12/old/anc.pkl','rb'));CH=pickle.load(open(B+'out12/x14/ch14.pkl','rb'));NOW=pickle.load(open(B+'out12/old/nownames.pkl','rb'))
def one(st,raw='raw/'):
    o=pickle.load(open(B+f"out12/old/{raw}{st}_o.pkl",'rb'));O=o['O'];h,w=O.shape;og=o['og'];n=len(og);P=np.load(B+f'out12/old/{st}_p.npy');M=o['M'];ids=o['ids'];km=o['r']*111.2;cl=float(np.cos(np.radians(o['y1']-o['r']*h/2)));ia={i:a for a,i in enumerate(ids)}
    g=(O>=0)&(M>=0)&(P>0);Z=np.zeros((len(ids),n));np.add.at(Z,(M[g],O[g]),P[g]);T=Z/np.maximum(Z.sum(1,keepdims=True),1);pp=np.maximum(Z.sum(0),1)
    ym,xm=np.nonzero((P>0)&(M>=0));pw=P[ym,xm];mv=M[ym,xm];m1=np.bincount(mv,pw,minlength=len(ids))+1e-9;mx=np.bincount(mv,pw*xm,minlength=len(ids))/m1;my=np.bincount(mv,pw*ym,minlength=len(ids))/m1
    ys,xs=np.nonzero(O>=0);v=O[ys,xs];c=np.maximum(np.bincount(v,minlength=n),1);cx=np.bincount(v,xs,minlength=n)/c;cy=np.bincount(v,ys,minlength=n)/c;rad=np.sqrt(c/np.pi*cl)*km;kn={q[1]:k for k,q in enumerate(og)};rel=collections.defaultdict(list)
    for a,i in enumerate(ids):
        s,no=i.split('-');q=CH.get((s,int(no)))
        if not q or not q[0]:continue
        old=q[1][2] if q[0]==1 else q[1][1];nm=q[1][3] if q[0]==1 else q[1][2];k=kn.get(old)
        if k is None:continue
        if q[0]==2 or same(og[k][2],NOW.get(i,''))>=.86:rel[k].append(a)
    def disc(xi,yi,k,rk=1.5):
        a=int(rk/km)+1;y0,y1,x0,x1=max(0,int(yi)-a),min(h,int(yi)+a+1),max(0,int(xi)-a),min(w,int(xi)+a+1);S=O[y0:y1,x0:x1]
        if not S.size:return 0.
        yy,xx=np.mgrid[y0:y1,x0:x1];d=np.hypot((xx-xi)*cl,yy-yi)*km;m=(d<=rk)&(S>=0);p=np.exp(-(d/(rk*.5))**2)*m;return float(p[S==k].sum()/p.sum()) if p.sum()>0 else 0.
    pix=lambda q:((q[0]-o['x0'])/o['r'],(o['y1']-q[1])/o['r']);sl=nd.find_objects(O.astype(np.int32)+1,max_label=n);L=[];AN={};HP={};A1={};T1={};V=np.zeros((n,2));kind=np.zeros(n,int)
    for d in R[st]:
        k=d['k']
        if sl[k] is None:continue
        dirs=key(og[k][2])[1];ev=[]
        if rel[k]:
            a=rel[k];t=max(T[z,k] for z in a);u=Z[a,k].sum()/pp[k];ev.append(('new',min(1.,2*max(t,u)),3.));nc=(float(np.average([mx[z] for z in a],weights=[m1[z] for z in a])),float(np.average([my[z] for z in a],weights=[m1[z] for z in a])))
        else:nc=None
        sf=d.get('sf') if d.get('sf') and d['sf'][2]>=3 else None;tn=d.get('tn') if not dirs else None
        if sf:p=pix(sf);ev.append(('ps',disc(*p,k),2. if sf[2]>=6 else 1.))
        if tn:q=pix(tn);T1[k]=(float(q[0]),float(q[1]));ev.append(('town',disc(*q,k),2.))
        if d.get('vn') and not tn and not(sf and sf[2]>=6):r=pix(d['vn']);ev.append(('vill',disc(*r,k,1.),1.))
        if not ev:continue
        if sf and sf[2]>=6 and disc(*p,k)>.5:HP.setdefault(k,[]).append((float(p[0]),float(p[1])))
        if tn and disc(*q,k)>.5:HP.setdefault(k,[]).append((float(q[0]),float(q[1])))
        W=sum(e[2] for e in ev);s=sum(e[1]*e[2] for e in ev)/W;kind[k]=1
        if nc or (sf and sf[2]>=6) or tn:c1=nc or (p if sf and sf[2]>=6 else q);A1[k]=(float(c1[0]),float(c1[1]))
        if not(s<.35 and W>=2 and max(e[1] for e in ev)<.62):continue
        # the place it must hold
        A=[(p,'ps')] if sf and sf[2]>=6 else [];A+=[(q,'town')] if tn else [];A+=[(p,'ps')] if sf and sf[2]<6 else [];A+=[(nc,'new')] if nc else []
        far=lambda a,b:np.hypot((a[0]-b[0])*cl,a[1]-b[1])*km
        a=A[0]
        if nc:
            if dirs or st=='mh' and False:a=(nc,'new')
            elif far(a[0],nc)>max(9,1.2*rad[k]):
                g_=[z for z in A if far(z[0],nc)<=max(9,1.2*rad[k])];a=g_[0]
        elif len(A)>1 and far(A[0][0],A[1][0])>8:a=max(A[:2],key=lambda z:disc(*z[0],k,6.))
        y0,x0=max(0,sl[k][0].start-1),max(0,sl[k][1].start-1);C=np.pad(O[sl[k]]==k,1);D=nd.distance_transform_edt(C)*km*np.sqrt(cl);dep=min(3.,.35*rad[k],.8*D.max());yy,xx=np.nonzero(D>=dep);yy=yy+sl[k][0].start-1;xx=xx+sl[k][1].start-1;e=np.hypot((xx-a[0][0])*cl,yy-a[0][1]);i=int(np.argmin(e));dx,dy=a[0][0]-xx[i],a[0][1]-yy[i];dist=float(e[i]*km);agree=len([1 for z in A if far(z[0],a[0])<8])>1
        if dist>28 and not agree:L.append((og[k][1],og[k][2],'too far to be sure',round(dist,1),a[1],ev));continue
        V[k]=dx,dy;kind[k]=2;AN[k]=(float(a[0][0]),float(a[0][1]));L.append((og[k][1],og[k][2],'moves',round(dist,1),a[1],[(e_[0],round(e_[1],2),e_[2]) for e_ in ev],round(float(rad[k]),1)))
    # seats without a sign of their own go along with their neighbours in the same town
    K=np.nonzero(kind>0)[0]
    for k in range(n):
        if kind[k] or sl[k] is None or not len(K):continue
        dd=np.maximum(0,np.hypot((cx[K]-cx[k])*cl,cy[K]-cy[k])*km-.6*(rad[K]+rad[k]));w_=np.exp(-(dd/3.5)**2);
        if w_.sum()<.8 or not (kind[K]==2)[w_>.2].any():continue
        m=(w_[:,None]*V[K]).sum(0)/w_.sum();q=float(np.hypot(m[0]*cl,m[1])*km)
        if (w_*(kind[K]==2)).sum()/w_.sum()>.55 and q>1:V[k]=m;kind[k]=3;L.append((og[k][1],og[k][2],'goes along',round(q,1)))
    return st,V,kind,L,AN,HP,A1,T1
if __name__=='__main__':
    from old3 import CODE
    t=time.time();out={}
    with Pool(4) as p:
        for st,V,kind,L,AN,HP,A1,T1 in p.imap_unordered(one,sorted(CODE,key=lambda s:-os.path.getsize(B+f'out12/old/{s}_o.pkl')),chunksize=1):
            out[st]=(V,kind,AN,HP,A1,T1);print('==',st,'named places known',int((kind>0).sum()),'moved',int((kind==2).sum()),'along',int((kind==3).sum()))
            for l in sorted(L):print('   ',*l)
    pickle.dump(out,open(B+'out12/old/shift.pkl','wb'));print(sum(int((k==2).sum()) for V,k,*_ in out.values()),sum(int((k==3).sum()) for V,k,*_ in out.values()),round(time.time()-t),'s')
