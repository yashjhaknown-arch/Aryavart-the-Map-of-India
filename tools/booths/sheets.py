# scanned result sheets of one election → par_KEY.pkl: every booth whose votes add up. sheets.py KEY [file numbers]
import sys;sys.path.insert(0,'work/ocr')
import grid,net,cv2,numpy as np,pymupdf,collections,glob,re,os,pickle,itertools
from multiprocessing import Pool
B='work/b14/'
ROT={0:None,90:cv2.ROTATE_90_CLOCKWISE,270:cv2.ROTATE_90_COUNTERCLOCKWISE,180:cv2.ROTATE_180}
def fits(r,X):# does a row stand under the columns X (their middles)?
    d=np.array([(c[0]+c[2])/2 for c in r],float)-X;d-=np.median(d);g=np.diff(X);w=np.minimum(np.r_[g[0],g],np.r_[g,g[-1]]);return bool((np.abs(d)<.45*w).all())
def byloose(im):# rows and columns by the numbers alone, without the printed lines
    r=grid.loose(im);w=collections.Counter(len(x) for x in r)
    if not w:return []
    k=w.most_common(1)[0][0];G=[x for x in r if len(x)==k]
    if len(G)<3:return []
    L=np.array([[(c[0],c[2]) for c in x] for x in G]);l0,l1=L[:,:,0].min(0),L[:,:,1].max(0)
    if (l0[1:]<l1[:-1]).any():# a slanted sheet: the columns follow the nearest full row
        l0,l1=None,None
    R=[]
    M=np.median(np.array([[(c[0]+c[2])/2 for c in x] for x in G]),0)
    if (np.diff(M)<=0).any():return []
    G=[x for x in G if fits(x,M)] or G
    for x in r:# every number goes to the column it stands under
        if len(x)==k and fits(x,M):R.append(x);continue
        y0,y1=int(np.median([c[1] for c in x])),int(np.median([c[3] for c in x]));g=min(G,key=lambda g:abs(g[0][1]-y0));a,b=(l0,l1) if l0 is not None else ([c[0]-3 for c in g],[c[2]+3 for c in g])
        if sum(any(c[0]<b[j]+2 and c[2]>a[j]-2 for j in range(k)) for c in x)<.8*len(x) or len(x)>k+1:continue
        R.append([(int(u),y0,int(v),y1) for u,v in zip(a,b)])
    return R
def _cut(im,c):
    try:return grid.cut(im,c)
    except ValueError:return None# nothing but the edge of a line
def lattice(im,O,o,k):# rows that were not found, or cut in the wrong place: read again where the even spacing of the proven rows puts them; taken only when they add up
    c=lays([(y,r) for (y,_),r in zip(O,o)])
    if not c:return O,o
    (n,a,j),m=c.most_common(1)[0]
    if m<5 or m<.3*len(O):return O,o
    def good(r):
        v=[val(t) for t in r[a:j+1]];return None not in v and v[-1]>=20 and sum(v[:-1])==v[-1]
    G=[i for i,r in enumerate(o) if good(r)];D=[O[y][0]-O[x][0] for x,y in zip(G,G[1:])];D=[d for d in D if d>9]
    if len(G)<5 or not D:return O,o
    D.sort();pi=float(np.median(D[:max(3,int(.8*len(D)))]))
    if sum(abs(d/pi-round(d/pi))<.14 for d in D)<.7*len(D):return O,o# rows of uneven height
    def read(Q):
        L=[[_cut(im,c) if c[1]>=0 and c[3]<im.shape[0] else None for c in r] for _,r in Q];I=[(i,j2) for i,r in enumerate(L) for j2,q in enumerate(r) if q is not None];T=net.read2([L[i][j2] for i,j2 in I],True) if I else [];w=[[('',0,[])]*k for _ in Q]
        for (i,j2),t in zip(I,T):w[i][j2]=t
        return w
    N=[]
    for x,y in zip(G,G[1:]):
        q=round((O[y][0]-O[x][0])/pi)
        if q<2 or abs((O[y][0]-O[x][0])/pi-q)>.3 or q>30:continue
        for i in range(1,q):
            t=i/q;N.append((O[x][0]+(O[y][0]-O[x][0])*t,[tuple(int(round(u+(v-u)*t)) for u,v in zip(p,z)) for p,z in zip(O[x][1],O[y][1])]))
    w=read(N) if N else [];A=[(N[i],r) for i,r in enumerate(w) if good(r)]
    i0,i1=G[0],G[-1];st=max(1,round((O[i1][0]-O[i0][0])/pi));dx=[(z[0]-p[0])/st for p,z in zip(O[i0][1],O[i1][1])]
    for g,sg in((i0,-1),(i1,1)):
        i=1
        while i<40:
            Q=[]
            for e in range(i,i+3):
                y=O[g][0]+sg*e*pi
                if y<0 or y>im.shape[0]:break
                Q.append((y,[(int(c[0]+sg*e*d),int(c[1]+sg*e*pi),int(c[2]+sg*e*d),int(c[3]+sg*e*pi)) for c,d in zip(O[g][1],dx)]))
            if not Q:break
            w=read(Q);h=[good(r) for r in w];A+=[(q,r) for q,r,z in zip(Q,w,h) if z]
            if not any(h):break
            i+=3
    # a row read a second time from between two rows (the same votes as its neighbour) is no row of its own
    vt=lambda r:tuple(val(t) for t in r[a:j+1]);Z=sorted([(O[i][0],0,vt(o[i]),None) for i in G]+[(q[0],1,vt(r),(q,r)) for q,r in A],key=lambda t:(t[0],t[1]));A=[]
    for n0,(y,new,v,x) in enumerate(Z):
        if new and not any(abs(Z[m][0]-y)<1.7*pi and Z[m][2]==v and (not Z[m][1] or m<n0) for m in range(max(0,n0-3),min(len(Z),n0+4)) if m!=n0):A.append(x)
    if not A:return O,o
    E=[(O[i],o[i]) for i in range(len(O)) if i in set(G) or not any(abs(q[0]-O[i][0])<.62*pi for q,_ in A)]
    for q,r in A:
        if not any(abs(q[0]-O[i][0])<.5*pi for i in G):E.append((q,r))
    E.sort(key=lambda t:t[0][0]);return [e[0] for e in E],[e[1] for e in E]
def cells(im,keep=False,loose=False):# → rows of read cells, all with the same number of columns
    im=grid.straight(im);R=[] if loose else grid.table(im)[0]
    q=collections.Counter(len(r) for r in R if len(r)>5)
    if loose or not q or max(q.values())<6:
        w=byloose(im);v=collections.Counter(len(x) for x in w)
        if loose or w and max(v.values())>max(q.values(),default=0)+2:R=w
    if len(R)<2:return None
    c=collections.Counter();[c.update({len(r):1}) for r in R if len(r)>5]
    if not c:return None
    k=c.most_common(1)[0][0];G=[r for r in R if len(r)==k];X=np.median(np.array([[(q[0],q[2]) for q in r] for r in G],float),0)# the columns
    M=X.mean(1);ok=[i for i,r in enumerate(G) if (np.diff(M)>0).all() and fits(r,M)]
    if len(ok)>=max(2,.5*len(G)):G=[G[i] for i in ok]# a row with one line too many and one too few would shift its votes
    hh=float(np.median([r[0][3]-r[0][1] for r in G]));Y=[]
    for r in R:
        if any(r is g for g in G):Y.append((np.mean([q[1] for q in r]),r));continue
        # a row with a broken line: its cells are cut at the columns of the others
        y=[(q[1],q[3]) for q in r if abs(q[3]-q[1]-hh)<.35*hh]
        if len(y)<max(2,.25*len(r)) or r[0][0]>X[k//2][0] and r[-1][2]<X[k//2][0]:continue
        a,b=np.median(y,0);g=min(G,key=lambda g:abs(g[0][1]-a));Y.append((a,[(int(c[0]),int(a),int(c[2]),int(b)) for c in g] if abs(np.array([c[0] for c in g])-X[:,0]).max()<60 else [(int(x0),int(a),int(x1),int(b)) for x0,x1 in X]))# the columns of the nearest whole row: many sheets are slanted
    Y.sort(key=lambda t:t[0]);Z=[]
    for y,r in Y:# parts of one row only once, the whole one first
        if Z and y-Z[-1][0]<.5*hh:
            if len(set(len(q) for q in(r,)))==1 and any(r is g for g in G) and not any(Z[-1][1] is g for g in G):Z[-1]=(y,r)
            continue
        Z.append((y,r))
    P=[b[0]-a[0] for a,b in zip(Z,Z[1:])];pi=float(np.median(P)) if P else 0;O=[]
    for n,(y,r) in enumerate(Z):# rows between two others that were not found
        if n and pi>10:
            g=(y-Z[n-1][0])/pi;q=round(g)
            if 2<=q<=6 and abs(g-q)<.18:
                for i in range(1,q):
                    t=i/q;O.append((Z[n-1][0]+(y-Z[n-1][0])*t,[tuple(int(round(u+(v-u)*t)) for u,v in zip(a,b)) for a,b in zip(Z[n-1][1],r)]))
        O.append((y,r))
    L=[[_cut(im,c) for c in r] for _,r in O];I=[(i,j) for i,r in enumerate(L) for j,q in enumerate(r) if q is not None];T=net.read2([L[i][j] for i,j in I],True);o=[[('',0,[])]*k for _ in O]
    for (i,j),t in zip(I,T):o[i][j]=t
    if not keep:O,o=lattice(im,O,o,k)
    N=[i for i in range(len(o)) if sum(t[0]!='' for t in o[i])>=.3*k]
    if len(N)>=4 and not keep:
        bl=[j for j in range(2,k) if sum(o[i][j][0]=='' for i in N)>=.97*len(N)-(len(N)>=8)]
        if bl and k-len(bl)>=4:o=[[t for j,t in enumerate(r) if j not in bl] for r in o];k-=len(bl)
    if keep:return [(y,r) for (y,_),r in zip(O,o)],k,L,[r for _,r in O],im
    return [(y,r) for (y,_),r in zip(O,o)],k
def val(t):return int(t[0]) if t[0].isdigit() and len(t[0])<8 else None
def lays(R):
    c=collections.Counter()
    for y,r in R:
        v=[val(t) for t in r];n=len(v)
        for a in(1,2,0,3,4):
            z=0
            for j in range(a,n):
                if v[j] is None:break
                if j-a>=2 and (v[j]==z or v[j]==z*10 and z>=60) and z>=20:c[(n,a,j)]+=1
                z+=v[j]
    return c
def strong(im):# weak or uneven print: the paper made even, broken strokes closed
    g=im.astype(np.float32);k=cv2.resize(im,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);k=cv2.medianBlur(cv2.dilate(k,np.ones((3,3),np.uint8)),9);bg=cv2.resize(k,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    g=np.clip(g/np.maximum(bg,40)*245,0,255);g=cv2.GaussianBlur(g,(3,3),0);g=cv2.erode(g,np.ones((2,2),np.uint8));return np.clip(255-(250-g)*1.7,0,255).astype(np.uint8)
def skip(R):# a column between the votes and their total that does not belong to it: NOTA printed twice, or a column of words
    c=collections.Counter()
    for y,r in R:
        v=[val(t) for t in r];n=len(v)
        for a in(1,2,0,3):
            for j in range(a+3,n):
                if v[j] is None or v[j]<20:continue
                w=v[a:j];no=[i for i,x in enumerate(w) if x is None]
                if len(no)>1:continue
                z=sum(x or 0 for x in w)
                if len(no)==1:
                    if z==v[j]:c[(n,a,j,a+no[0])]+=1
                elif z>v[j]:
                    for i in range(1,len(w)):
                        if w[i]==z-v[j]:c[(n,a,j,a+i)]+=1
    return c
def best(c):
    if not c:return None
    # a leading column of zeros or a first column that is always 0 gives several answers: the leftmost start that holds as often
    m=max(c.values());q=[(k,v) for k,v in c.items() if v>=.9*m];return max(q,key=lambda t:(t[0][2]-t[0][1],-t[0][1]))[0]
def near(a,b):# are two numbers one misread digit apart
    if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))<=1
    if abs(len(a)-len(b))==1:
        l,s=(a,b) if len(a)>len(b) else (b,a);return any(l[:i]+l[i+1:]==s for i in range(len(l)))
    return False
def right(r,a,j,q):# → votes, total, 0 as read / 1 one cell worked out / None
    v=[val(t) for t in r];T=v[j];no=[i for i in range(a,j) if v[i] is None];S=sum(x or 0 for x in v[a:j]);T2=None
    if q and all(x is not None for x in v[j+1:q+1]):T2=v[q]-sum(v[j+1:q])
    if not no and (T==S or S>=60 and T==S*10):return v[a:j],S,0
    if not no and T2==S and S>0:return v[a:j],S,1
    aim=T if T is not None and (T==T2 or T2 is None or r[j][1]>.97) else T2 if T2 is not None else T
    if aim is None:return None
    if len(no)==1:
        i=no[0];z=aim-S
        if z>=0 and (r[i][0]=='' and (z<10) or r[i][0]!='' and len(str(z))<=len(r[i][0])+1) and (T==T2 or r[j][1]>.9):v[i]=z;return v[a:j],aim,1
        return None
    if no:return None
    ok=[]
    for i in range(a,j):
        z=v[i]+aim-S
        if z<0 or not near(str(z),r[i][0]):continue
        s=str(z);w=r[i][0];p=0
        if len(s)==len(w):
            d=[n for n in range(len(s)) if s[n]!=w[n]];al=(r[i][2][d[0]] if d and d[0]<len(r[i][2]) else None) or ('',0);p=al[1] if al[0]==s[d[0]] else .0
        ok.append((p+(1-r[i][1])*.5,i,z))
    ok.sort(reverse=True)
    if ok and (T==T2 or len(ok)==1) and ok[0][0]>.03 and (len(ok)==1 or ok[0][0]>3*ok[1][0]):v[ok[0][1]]=ok[0][2];return v[a:j],aim,1
    return None
def turned(z,kr=None):# a sheet by counting rounds → rows of booths: number, candidates …, total
    X,k,L,O,st=z;M=[r for _,r in X];n=len(M);best_=None
    if n<4:return None
    V=[[val(t) for t in r] for r in M];num=lambda t:bool(re.match(r'\d{1,3}[A-Z]?$',t[0]))
    for t in range(n-1,3,-1):# the row of the totals
        for a in range(0,min(4,t-2)):
            ok=0
            for c in range(1,k):
                if V[t][c] is None or V[t][c]<20:continue
                w=[V[i][c] for i in range(a,t)]
                if None in w:continue
                if sum(w)==V[t][c]:ok+=1
            if ok and (best_ is None or ok>best_[0]):best_=(ok,a,t)
    if not best_ or best_[0]<3:return None
    ok,a,t=best_;h=max(range(0,a+1),key=lambda i:sum(num(x) for x in M[i][1:])) if a else None
    return ok,a,t,h,X
def rounds(f):# all pages of such a file
    d=pymupdf.open(f);O=[];bad=[];seq=0;K=collections.Counter();P_=[]
    for n in range(len(d)):
        im=grid.page(d[n]);b=None
        for t in(0,90,270,180):
            z=cells(im if t==0 else cv2.rotate(im,ROT[t]),True)
            if not z:continue
            u=turned(z)
            if u and (b is None or u[0]>b[0]):b=u+(z[1],)
            if b and b[0]>.5*z[1]:break
        P_.append(b)
        if b:K[b[2]-b[1]]+=b[0]
    if not K:return f,dict(B=[],T=[],bad=[],k=0,SH=None,pages=len(d),un=len(d))
    kk=K.most_common(1)[0][0];un=0
    for n,b in enumerate(P_):
        if not b or b[2]-b[1]!=kk:un+=1;continue
        ok,a,t,h,X,k=b;M=[r for _,r in X]
        for c in range(1,k):
            r=[M[i][c] for i in range(a,t+1)];w=right(r,0,kk,None);hd=M[h][c][0] if h is not None else '';seq+=1
            if val(M[t][c]) is None and not w:continue
            if w and w[1]>2000:continue
            if not w:
                if sum(val(x) is not None for x in r)>=.6*len(r):bad.append((n,c,[hd],[x[0] for x in r],seq))
                continue
            O.append(dict(p=n,y=c,h=[hd],v=w[0],t=w[1],e=[],fix=w[2],lab='',x0=0,seq=seq,hc=[M[h][c][1]] if h is not None else [0]))
    return f,dict(B=O,T=[],bad=bad,k=kk,SH=[('scan',kk+2,1,kk+1,None)],pages=len(d),un=un,fx=sum(b['fix'] for b in O),turned=1)
WANT={}# seat → number of candidates in the official result, when it is known
ZERO=set()# seats whose sheets print a dash, or nothing, for no votes; every row must still add up
def dash(im):
    x=cells(im,True)
    if not x:return x
    R=[]
    for y,r in x[0]:
        f=sum(t[0]!='' for t in r);R.append((y,[t if t[0]!='' else ('0',.5,[]) for t in r] if f>=4 else r))
    return R,x[1]
def layw(X,W):# only arrangements with that many columns of votes (NOTA may be one more); one misread number per row is allowed
    c=collections.Counter()
    for y,r in X:
        n=len(r)
        for a in range(5):
            for j in(a+W,a+W+1):
                if j<n and (val(r[j]) or 0)>=20 and right(r,a,j,None) is not None:c[(n,a,j)]+=1
    return c
def one(f):
    try:
        d=pymupdf.open(f);PG=[];last=0;W=WANT.get(num(f));Z0=num(f) in ZERO;lays=globals()['lays'] if not W else lambda X:layw(X,W)
        for n in range(len(d)):
            try:im=grid.page(d[n])
            except Exception:PG.append(None);continue
            hi=im.shape[0]>im.shape[1]*1.05;tr=[0,180] if not hi else [90,270,0,180,'s'];tr=sorted(tr,key=lambda t:t!=last);b=None# s: a wide sheet squeezed onto an upright page
            for t in tr:
                i2=cv2.resize(im,(im.shape[0],round(im.shape[0]/1.414)),interpolation=cv2.INTER_AREA) if t=='s' else im;x=(dash if Z0 else cells)(i2 if t in(0,'s') else cv2.rotate(i2,ROT[t]))
                if not x:continue
                c=lays(x[0]);g=max(c.values()) if c else 0
                if b is None or g>b[0]:b=(g,x,t,i2)
                if g>=.5*len(x[0]):break
            if not Z0 and (not b or b[0]<.34*len(b[1][0])):# upright lines with gaps: two columns were read as one
                for gp in(13,-2.5,-5):
                    grid.GAP=gp
                    for t in [t for t in tr if t!='s'][:2]:
                        x=cells(im if t==0 else cv2.rotate(im,ROT[t]))
                        if not x:continue
                        c=lays(x[0]);g=max(c.values()) if c else 0
                        if g and (b is None or g>b[0]):b=(g,x,t,im)
                    grid.GAP=0
                    if b and b[0]>=.34*len(b[1][0]):break
            if W and (not b or b[0]==0):# pale lines: once more with the print made stronger
                for lo in(False,True):
                    for t in[t for t in tr if t!='s']:
                        i2=strong(im);x=cells(i2 if t==0 else cv2.rotate(i2,ROT[t]),loose=lo)
                        if not x:continue
                        c=lays(x[0]);g=max(c.values()) if c else 0
                        if g and (b is None or g>b[0]):b=(g,x,t,i2)
                    if b and b[0]>0:break
            if b and b[0]>0:last=b[2]
            PG.append([b[0],b[1],0 if b[2]=='s' else b[2],b[3]] if b else [0,None,0,im])
        c=collections.Counter()
        for b in PG:
            if b and b[1]:c.update(lays(b[1][0]))
        l=best(c);sk=collections.Counter();tot=collections.Counter()
        for b in PG:
            if b and b[1]:sk.update(skip(b[1][0]));tot[b[1][1]]+=len(b[1][0])
        if sk and tot:# taken only when many more rows add up without that column than with it
            (n0,a0,j0,s0),m0=sk.most_common(1)[0]
            if m0+(c.get((n0,a0,j0),0))>=max(6,.4*tot[n0],1.5*(c.get(l,0) if l else 0)):
                for b in PG:
                    if b and b[1] and b[1][1]==n0:b[1]=[[(y,[t for i,t in enumerate(r) if i!=s0]) for y,r in b[1][0]],n0-1]
                c=collections.Counter()
                for b in PG:
                    if b and b[1]:c.update(lays(b[1][0]))
                l=best(c);SKP=(n0,s0)
            else:SKP=None
        else:SKP=None
        if not l:return f,dict(B=[],T=[],bad=[],k=0,SH=None,pages=len(PG),un=len(PG))
        n,a,j=l;m1=collections.Counter();m0=collections.Counter();NX=None
        for b in PG:
            if b and b[1] and b[1][1]==n:
                for y,r in b[1][0]:
                    v=[val(t) for t in r]
                    if any(x is None for x in v[a:j+1]) or v[j]<20:continue
                    z=sum(v[a:j])
                    for x in range(j+1,n):
                        if v[x]:
                            m1[x]+=z+v[x]==v[j];m0[x]+=z==v[j]
        if m1:
            x,m=m1.most_common(1)[0]
            if m>max(2,1.5*m0[x]):NX=x
        def less(X):# the total without NOTA
            if not X or NX is None or X[1]!=n:return X
            o=[]
            for y,r in X[0]:
                t,w=val(r[j]),val(r[NX])
                if t is not None and w is not None and 0<=w<=t:r=list(r);r[j]=(str(t-w),min(r[j][1],r[NX][1]),r[j][2] if w==0 else [])
                o.append((y,r))
            return [o,X[1]]
        for b in PG:
            if b and b[1]:b[1]=less(b[1])
        qs=collections.Counter()
        for b in PG:
            if b and b[1] and b[1][1]==n:
                for y,r in b[1][0]:
                    v=[val(t) for t in r];z=v[j] or 0
                    for q in range(j+1,n):
                        if v[q] is None:break
                        if v[q]==z and q>j+1 and z>20 and any(v[j+1:q]):qs[q]+=1
                        z+=v[q]
        q=qs.most_common(1)[0][0] if qs else None;O=[];T=[];bad=[];un=0;fx=0;seq=0
        run=[]
        def rows(x):# one reading of a page → [(y, head, votes or None, total, extras, worked out, sureness, cells)]
            if not x:return None
            X,k=x
            if k!=n:# this page has other columns: only when its own sums agree
                l2=best(lays(X))
                if not l2 or l2[2]-l2[1]!=j-a:return None
                n2,a2,j2=l2;q2=None
            else:
                a2,j2,q2=a,j,q
                if len(X)>4 and sum(right(r,a,j,q) is not None for _,r in X)<.3*len(X):# as many columns, but moved: the first ones were cut off
                    l2=best(lays(X))
                    if l2 and l2[2]-l2[1]==j-a and sum(right(r,l2[1],l2[2],None) is not None for _,r in X)>.5*len(X):n2,a2,j2=l2;q2=None
            o=[]
            for y,r in X:
                w=right(r,a2,j2,q2);h=[t[0] for t in r[:a2]]
                if not w:
                    if sum(val(t) is not None for t in r[a2:j2+1])>=.6*(j2-a2+1):o.append([y,h,None,0,[],0,[x[1] for x in r[:a2]],[t[0] for t in r]])
                    continue
                v,t,fi=w
                if t<1 and not any(x.isdigit() for x in h):continue
                e=[val(x) for x in r[j2+1:]];o.append([y,h,v,t,[x if x is not None else 0 for x in e],fi,[x[1] for x in r[:a2]],[t[0] for t in r]])
            return o
        for p,b in enumerate(PG):
            if not b:un+=1;continue
            X=rows(b[1]);g=sum(r[2] is not None for r in X) if X else 0;tb=b[2]
            if not X or len(X)-g>1:# the second reading, by the numbers instead of the lines
                for t,lo_,st_ in([(b[2],True,False),(b[2],False,True),(b[2],True,True)] if X else [(t,l_,s_) for l_,s_ in((True,False),(False,True)) for t in([0,180] if b[3].shape[0]<=b[3].shape[1]*1.05 else [90,270,0,180])]):
                    if X and sum(r[2] is None for r in X)<=1 and g:break
                    try:
                        im=strong(b[3]) if st_ else b[3];Z=dash(im if t==0 else cv2.rotate(im,ROT[t])) if Z0 else cells(im if t==0 else cv2.rotate(im,ROT[t]),loose=lo_)
                        if Z and SKP and Z[1]==SKP[0]:Z=[[(y,[t2 for i,t2 in enumerate(r) if i!=SKP[1]]) for y,r in Z[0]],Z[1]-1]
                        Z=rows(less(Z))
                    except Exception:Z=None
                    if not Z:continue
                    gz=sum(r[2] is not None for r in Z)
                    if not X or not g:
                        if gz>2:X,g=Z,gz;break
                        continue
                    ys=np.diff(sorted(r[0] for r in X));hh=float(np.median(ys)) if len(ys) else 30
                    # the numbers alone stand lower than the top of their row: both readings are laid over one another by the rows they share
                    dl=[r[0]-m[0] for r in Z if r[2] is not None for m in X if m[2] is not None and list(m[2])==list(r[2]) and m[3]>20 and abs(m[0]-r[0])<1.3*hh]
                    if not dl and lo_:dl=[r[0]-max(x[0] for x in X if x[0]<=r[0]+4) for r in Z if any(x[0]<=r[0]+4 for x in X)]
                    if dl:
                        dl=float(np.median(dl))
                        if abs(dl)>.12*hh:
                            for r in Z:r[0]-=dl
                    for r in Z:
                        if r[2] is None:continue
                        m=min(X,key=lambda x:abs(x[0]-r[0]))
                        if abs(m[0]-r[0])<.5*hh:
                            if m[2] is None or m[5] and not r[5]:
                                if len(r[1])==len(m[1]) or not m[1]:m[1:]=r[1:]
                                else:m[2:6]=r[2:6]
                        else:X.append(r)
                    X.sort(key=lambda r:r[0])
            if not X:un+=1;continue
            su=np.zeros(j-a);co=0;sl=np.zeros(j-a);cl=0
            for y,h,v,t,e,fi,hc,ce in X:
                seq+=1
                if v is None:bad.append((p,y,h,ce,seq));continue
                d1=dict(p=p,y=y,h=h,v=v,t=t,e=e,fix=fi,lab='',x0=0,seq=seq,hc=hc)
                if t>2600 or t>0 and (co>1 and np.array_equal(su,np.array(v)) or cl>1 and np.array_equal(sl,np.array(v)) or len(run)>1 and np.array_equal(sum(run),np.array(v))):T.append(d1);sl[:]=0;cl=0;continue
                su+=np.array(v);co+=1;sl+=np.array(v);cl+=1;run.append(np.array(v));fx+=fi;O.append(d1)
        if len(O)>6:# totals with a thousands comma lose their first digit: total + postal = grand total still holds
            A1,B1,C1=(np.array(q['v']) for q in O[-3:])
            if np.array_equal(A1+B1,C1) and C1.sum()>0 and O[-1]['p']==O[-3]['p']:T+=O[-3:];O=O[:-3]
        # postal votes stand between the total of the stations and the total of all: they are no station
        Q=sorted([(d1['seq'],0,d1) for d1 in O]+[(d1['seq'],1,d1) for d1 in T],key=lambda x:x[0])
        for x,y_,z in zip(Q,Q[1:],Q[2:]):
            A1,B1,C1=(np.array(q[2]['v']) for q in(x,y_,z))
            if y_[1]==0 and x[1] and A1.sum()>max(400,B1.sum()) and np.array_equal(A1+B1,C1):O=[q for q in O if q is not y_[2]];T.append(y_[2]);y_[2]['post']=1
        if len(Q)>2 and not any(q.get('post') for q in T):# the total itself was not proven: the last row before a grand total, without a number
            z=Q[-1];y_=Q[-2]
            if z[1] and not y_[1] and y_[2]['p']==len(PG)-1 and z[2]['t']>2600:
                s0=sum(np.array(q[2]['v']) for q in Q[:-1] if not q[1])
                if np.array_equal(s0,np.array(z[2]['v'])) and not any(any(ch.isdigit() for ch in h_) and len(h_)<4 for h_ in y_[2]['h'][:1]):O=[q for q in O if q is not y_[2]];T.append(y_[2]);y_[2]['post']=1
        return f,dict(B=O,T=T,bad=bad,k=j-a,SH=[('scan',n,a,j,q)],pages=len(PG),un=un,fx=fx)
    except Exception as e:return f,dict(B=[],T=[],bad=[],k=0,SH=None,pages=0,un=0,err=repr(e)[:90])
def twice(d):# a page that was scanned twice counts once
    seen={};pg=collections.defaultdict(list)
    for b in d['B']:pg[b['p']].append(b)
    out=set()
    for p in sorted(pg):
        q=[tuple(int(x) for x in b['v']) for b in pg[p] if b['t']>60];h=collections.Counter(seen[v] for v in q if v in seen)
        if h and h.most_common(1)[0][1]>=max(4,.7*len(q)):out.add(p);continue
        for v in q:seen.setdefault(v,p)
    if out:d['B']=[b for b in d['B'] if b['p'] not in out];d['bad']=[b for b in d.get('bad',[]) if (b.get('p') if isinstance(b,dict) else b[0]) not in out]
    return sorted(out)
def tail(d):# what stands after the total of the whole seat (postal votes, the total again) is no station
    if not d['B'] or not d['T']:return d
    S=sum(b['t'] for b in d['B']);Q=[t for t in d['T'] if t['t']>2600 and .85*S<=t['t']<=1.12*S]
    if Q:
        q=min(t['seq'] for t in Q);x=[b for b in d['B'] if b['seq']>q]
        if 0<len(x)<=4 and all(b['p']>=max(b2['p'] for b2 in d['B'])-1 for b in x):
            for b in x:b['post']=1
            i={id(b) for b in x};d['B']=[b for b in d['B'] if id(b) not in i];d['T']+=x
    return d
def number(d,ac=None):# the numbers of the stations: read alone they have no check, but they follow one another
    B=d['B']
    u=set();K=[]# sheets that were scanned twice
    for b in B:
        k=(b['h'][-1] if b['h'] else '',tuple(b['v']))
        if k in u and b['t']>40:continue
        u.add(k);K.append(b)
    if len(K)<.97*len(B):d['twice']=len(B)-len(K);B=d['B']=K
    if not B:return
    m=len(B[0]['h']);A=sorted(B+[dict(seq=0,h=[],hc=[])]*0,key=lambda b:b['seq'])
    def num(s):
        q=re.match(r'^(\d{1,3})\(?([A-D]?)\)?$',s);return (int(q[1]),q[2]) if q else None
    n=len(A);best_=None
    for c in range(m-1,-1,-1):# the last column before the candidates holds the number, in some states an earlier one
        V=[num(b['h'][c]) if c<len(b['h']) else None for b in A];good=[False]*n
        for i in range(n):
            if V[i] is None:continue
            s=0
            for k in range(max(0,i-4),min(n,i+5)):
                if k!=i and V[k]:
                    u,w=V[k][0]-V[i][0],A[k]['seq']-A[i]['seq'];s+=1 if (0<=u<=w if w>0 else w<=u<=0) else -1
            good[i]=s>=1
        if best_ is None or sum(good)>sum(best_[1])+.2*n:best_=(V,good)
    V,good=best_ or ([None]*n,[False]*n)
    if ac and m:# numbers written as 37/13, the stroke not read
        for c in range(m-1,-1,-1):
            q=[b['h'][c] if c<len(b['h']) else '' for b in A];p=str(ac)
            if sum(x.startswith(p) and len(x)>len(p) for x in q)<.8*n:continue
            W=[num(x[len(p):]) if x.startswith(p) else None for x in q];g=[]
            for i in range(n):
                g.append(W[i] is not None and sum((1 if (0<=W[k][0]-W[i][0]<=A[k]['seq']-A[i]['seq'] if k>i else A[k]['seq']-A[i]['seq']<=W[k][0]-W[i][0]<=0) else -1) for k in range(max(0,i-4),min(n,i+5)) if k!=i and W[k])>=1)
            if sum(g)>sum(good)+2:V,good=W,g
    if sum(good)<.5*n and not d.get('un'):# numbers written as 37/13 or not at all: the rows are counted
        Q=sorted([(b['seq'],b) for b in A]+[(x[4],None) for x in d['bad'] if [val((q,)) for q in x[3] if q][:4]!=list(range(val((next((q for q in x[3] if q),'0'),)) or 0,(val((next((q for q in x[3] if q),'0'),)) or 0)+4))],key=lambda t:t[0])
        for i,(_,b) in enumerate(Q):
            if b is not None:b['ps']=i+1
        d['nn']=0;d['counted']=1;return
    for i,b in enumerate(A):
        if good[i]:b['ps']=V[i][0] if not V[i][1] else f'{V[i][0]}{V[i][1]}';continue
        l=next((k for k in range(i-1,-1,-1) if good[k]),None);r=next((k for k in range(i+1,n) if good[k]),None);x=None
        if l is not None and A[l]['seq']+1==b['seq'] and not V[l][1] and (r is None or V[r][0]-V[l][0]==A[r]['seq']-A[l]['seq']):x=V[l][0]+1
        elif l is not None and r is not None and V[r][0]-V[l][0]==A[r]['seq']-A[l]['seq']:x=V[l][0]+b['seq']-A[l]['seq']
        elif r is not None and l is None and V[r][0]-(A[r]['seq']-b['seq'])>0:x=V[r][0]-(A[r]['seq']-b['seq'])
        b['ps']=x
    d['nn']=sum(b['ps'] is None for b in A)
def num(f):return int(re.match(r'\D*(\d+)',f.split('/')[-1])[1])
if __name__=='__main__':
    import warnings;warnings.filterwarnings('ignore');pymupdf.TOOLS.mupdf_display_errors(False)
    k=sys.argv[1];F=sorted([f for f in glob.glob(B+f'f/{k}/*') if f.lower().endswith('.pdf')],key=num)
    if len(sys.argv)>2:s=set(map(int,sys.argv[2].split(',')));F=[f for f in F if num(f) in s]
    o={}
    with Pool(4) as p:
        for f,d in p.imap_unordered(one,F,chunksize=1):
            n=num(f);twice(d);tail(d);number(d,n);d['f']=f.split('/')[-1]
            if n not in o or len(d['B'])>len(o[n]['B']):o[n]=d
    if len(sys.argv)<=2:pickle.dump(o,open(B+f'par_{k}.pkl','wb'),4)
    print(k,'files',len(F),'seats',len(o),'booths',sum(len(d['B']) for d in o.values()),'worked out',sum(d.get('fx',0) for d in o.values()),'not proven',sum(len(d['bad']) for d in o.values()),'pages not read',sum(d.get('un',0) for d in o.values()),'without number',sum(d.get('nn',0) for d in o.values()))
    for n,d in sorted(o.items()):
        if len(sys.argv)>2 or len(d['B'])<100 or len(d['bad'])>.05*len(d['B']) or d.get('un',0)>1:print('  ',n,d['f'],'booths',len(d['B']),'bad',len(d['bad']),'pages',d['pages'],'unread',d.get('un'),d['SH'],d.get('err',''),[b.get('ps') for b in d['B'][:4]],[b[2:] for b in d['bad'][:1]] if len(sys.argv)>2 else '')
