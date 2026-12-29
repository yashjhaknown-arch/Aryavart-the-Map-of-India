# teaching material: cells of rows whose votes add up (one missing cell may be worked out from the sum)
import sys;sys.path.insert(0,'work/ocr')
import grid,cv2,numpy as np,collections,pymupdf,glob,random,pickle,re,os
from multiprocessing import Pool
B='work/b14/f/'
def sheet(im):
    im=grid.straight(im);R,m=grid.table(im)
    if len(R)<4:return None
    k=collections.Counter(len(r) for r in R).most_common(1)[0][0];R=[r for r in R if len(r)==k];return R,[[grid.cut(im,c) for c in r] for r in R],k
def teach(X,L,k,out):
    N=[[int(s) if s.isdigit() and len(s)<7 else None for s in r] for r in X];c=pp.layout(N)
    c={q:v for q,v in c.items() if v>=3 and v>=.2*len(N)}
    if not c:return 0
    (n,a,j),v=max(c.items(),key=lambda t:(t[1],-t[0][1]));g=0
    for r,x,l in zip(N,X,L):
        no=[i for i in range(a,j+1) if r[i] is None]
        if len(no)==1 and l[no[0]] is not None:
            i=no[0];q=r[j]-sum(r[z] for z in range(a,j) if z!=i) if i<j else sum(r[a:j])
            if 0<=q<1500 and (len(str(q))-1)*7<l[i].shape[1]-12<len(str(q))*22+4:r=r[:];r[i]=q
            else:continue
        elif no:continue
        if sum(r[a:j])!=r[j] or r[j]<20:continue
        g+=1
        for i in range(a,j+1):
            if l[i] is not None:out.append((np.uint8(l[i]*255),str(r[i])))
        for i in list(range(0,a))+list(range(j+1,n)):
            if l[i] is not None and re.fullmatch(r'\d{1,6}|\d{1,3}\(?[A-D]\)?',x[i]):out.append((np.uint8(l[i]*255),x[i]))
    return g
def one(a):
    f,n=a;out=[]
    try:
        x=pymupdf.open(f);im=grid.page(x[n]);bst=0
        for rot in((None,) if im.shape[1]>im.shape[0]*1.05 else (cv2.ROTATE_90_CLOCKWISE,cv2.ROTATE_90_COUNTERCLOCKWISE)):
            s=sheet(im if rot is None else cv2.rotate(im,rot))
            if not s:continue
            R,L,k=s;I=[(i,j) for i,r in enumerate(L) for j,q in enumerate(r) if q is not None]
            T=read([L[i][j] for i,j in I]);X=[['']*k for _ in R]
            for (i,j),t in zip(I,T):X[i][j]=pp.fix(t)
            o=[];g=teach(X,L,k,o)
            if g>bst:bst=g;out=o;tot=len(R)
        return a,bst,out
    except Exception as e:return a,-1,[]
import pp;read=pp.read
if __name__=='__main__':
    random.seed(int(sys.argv[2]));J=[]
    for d in sys.argv[3].split(','):
        F=[f for f in sorted(glob.glob(B+d+'/*')) if f.lower().endswith('.pdf')]
        for f in random.sample(F,min(int(sys.argv[1]),len(F))):
            try:n=len(pymupdf.open(f));J.append((f,random.randrange(n)))
            except Exception:pass
    if len(sys.argv)>5:import net;read=net.read# teach with the own reader once it exists
    A=[];c=collections.Counter()
    with Pool(4) as p:
        for a,g,o in p.imap_unordered(one,J,chunksize=2):
            c[a[0].split('/')[-2],'some' if g>0 else 'none' if g==0 else 'error']+=1;A+=o
    pickle.dump(A,open(sys.argv[4],'wb'),4);print(len(J),'pages',len(A),'cells',dict(c),collections.Counter(len(t) for _,t in A).most_common(8))
