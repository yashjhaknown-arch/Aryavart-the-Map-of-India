# pages whose column lines were not all found: the columns of the file's best page are laid over them. tmpl.py KEY n,n → par_KEY.pkl
import sys;sys.path.insert(0,'work/ocr')
import sheets,grid,net,cv2,numpy as np,pymupdf,collections,pickle
from multiprocessing import Pool
pymupdf.TOOLS.mupdf_display_errors(False);K=sys.argv[1];PK=sheets.B+f'par_{K}.pkl'
def turn(im,t):return im if t==0 else cv2.rotate(im,sheets.ROT[t])
def fit(X,Y):# s,o: the columns X laid on the found borders Y
    b=None;E=X.ravel();F=np.sort(Y.ravel())
    for s in np.arange(.9,1.101,.004):
        e=E*s
        for o in {round(float(f-g)) for f in F[[0,1,len(F)//2,-2,-1]] for g in e[[0,1,2,3,4,5,-6,-5,-4,-3,-2,-1]]}|{round(float(F[len(F)//2]-g)) for g in e}:
            q=e+o;i=np.clip(np.searchsorted(F,q),1,len(F)-1);d=np.minimum(abs(F[i]-q),abs(F[i-1]-q));m=(d<5).sum()-.01*d.clip(0,9).sum()
            if b is None or m>b[0]:b=(m,s,o)
    return b
def job(a):
    n,d=a
    if not d.get('SH'):return n,None,'no layout'
    N,a_,j,q=d['SH'][0][1:5];f=sheets.B+f'f/{K}/'+(d.get('f') or f'{n}.pdf');D=pymupdf.open(f);ok=collections.Counter(b['p'] for b in d['B']);bd=collections.Counter(b[0] for b in d['bad']);T=None;tt=0
    for p in sorted(range(len(D)),key=lambda p:-ok[p])[:3]:# the best page gives the columns
        im=grid.page(D[p]);w=im.shape[0]<=im.shape[1]*1.05
        for t in((0,180) if w else (90,270,0)):
            z=sheets.cells(turn(im,t),True)
            if not z:continue
            X,k,L,O,st=z;o=[r for _,r in X];M=[i for i in range(len(o)) if sum(c[0]!='' for c in o[i])>=.3*k];bl=[c for c in range(2,k) if sum(o[i][c][0]=='' for i in M)>=.97*len(M)-(len(M)>=8)] if len(M)>=4 else []
            if k-len(bl)!=N:continue
            keep=[c for c in range(k) if c not in bl];g=sum(sheets.right([r[c] for c in keep],a_,j,q) is not None for r in o)
            if T is None or g>T[0]:B=np.array([[(c[0],c[2]) for c in r] for r in O],float);B-=np.median(B[:,:,0]-np.median(B[:,:,0],0),1)[:,None,None];T=(g,np.median(B,0)[keep],t)
            if g>.4*len(o):break
        if T and T[0]>5:break
    if not T or T[0]<3:return n,None,'no template'
    full=np.median([v for v in ok.values()]);new={};
    for p in range(len(D)):
        if ok[p]>=.8*max(ok.values()):continue
        im=grid.page(D[p]);w=im.shape[0]<=im.shape[1]*1.05;best=None
        for st_ in(False,True):
            for t in([T[2]]+[x for x in((0,180) if w else (90,270)) if x!=T[2]]):
                try:z=sheets.cells(turn(sheets.strong(im) if st_ else im,t),True)
                except Exception:z=None
                if not z:continue
                X,k,L,O,s2=z;B=np.array([[(c[0],c[2]) for c in r] for r in O],float);sh=np.median(B[:,:,0]-np.median(B[:,:,0],0),1);m=fit(T[1],np.median(B-sh[:,None,None],0))
                if not m or m[0]<.5*2*min(k,N):continue
                C=T[1]*m[1]+m[2];R=[];I=[]
                for i,r in enumerate(O):
                    y0=int(np.median([c[1] for c in r]));y1=int(np.median([c[3] for c in r]));R.append([(max(0,int(x0+sh[i])),y0,int(x1+sh[i]),y1) for x0,x1 in C])
                G=[[grid.cut(s2,c) if c[2]-c[0]>4 and c[0]<s2.shape[1]-4 else None for c in r] for r in R];I=[(i,c) for i,r in enumerate(G) for c,x in enumerate(r) if x is not None]
                if not I:continue
                V=net.read2([G[i][c] for i,c in I],True);o=[[('',0,[])]*N for _ in R]
                for (i,c),v in zip(I,V):o[i][c]=v
                P=[(R[i][0][1],r,sheets.right(r,a_,j,q)) for i,r in enumerate(o)];g=sum(x[2] is not None for x in P)
                if best is None or g>best[0]:best=(g,P)
                if g>.6*len(P):break
            if best and best[0]>.6*len(best[1]):break
        if best and best[0]>ok[p]+2:new[p]=best
    if not new:return n,None,'nothing gained'
    O=[b for b in d['B'] if b['p'] not in new];bad=[b for b in d['bad'] if b[0] not in new]
    for p,(g,P) in new.items():
        for i,(y,r,w) in enumerate(P):
            h=[x[0] for x in r[:a_]];sq=0
            if w:
                if w[1]<1 and not any(c.isdigit() for x in h for c in x):continue
                O.append(dict(p=p,y=y,h=h,v=w[0],t=w[1],e=[sheets.val(x) or 0 for x in r[j+1:]],fix=w[2],lab='',x0=0,seq=0,hc=[x[1] for x in r[:a_]]))
            elif sum(sheets.val(x) is not None for x in r[a_:j+1])>=.6*(j-a_+1):bad.append((p,y,h,[x[0] for x in r],0))
    A=sorted([(b['p'],b['y'],0,b) for b in O]+[(b[0],b[1],1,b) for b in bad],key=lambda x:x[:3]);O=[];bad=[]
    for i,(p,y,k_,b) in enumerate(A,1):
        if k_:bad.append(b[:4]+(i,))
        else:b['seq']=i;O.append(b)
    big=[b for b in O if b['t']>2600];O=[b for b in O if b['t']<=2600];e=dict(d,B=O,bad=bad,T=d['T']+big,un=max(0,d['un']-sum(ok[p]==0 for p in new)));return n,e,f"{len(d['B'])} → {len(O)} pages {sorted(new)}"
if __name__=='__main__':
    P=pickle.load(open(PK,'rb'));W=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [n for n,d in P.items() if d.get('un') or len(d['bad'])>30]
    with Pool(2) as po:
        for n,e,m in po.imap_unordered(job,[(n,P[n]) for n in W if n in P]):
            print(n,m,flush=True)
            if e:sheets.twice(e);sheets.tail(e);sheets.number(e,n);P[n]=e
    pickle.dump(P,open(PK,'wb'),4)
