# more teaching material, read by the first reader: proven rows as they are, and the same cells after a bad scan
import sys;sys.path.insert(0,'work/ocr')
import sheets,grid,cv2,numpy as np,pymupdf,glob,random,pickle,re,collections
from multiprocessing import Pool
B=sheets.B
def worse(im,rnd):# the whole page as a poor scanner would give it
    h,w=im.shape;W=rnd.randint(760,1500);s=W/w;q=cv2.resize(im,(W,round(h*s)),interpolation=cv2.INTER_AREA)
    if rnd.random()<.4:q=cv2.GaussianBlur(q,(3,3),rnd.uniform(.3,.9))
    if rnd.random()<.5:q=np.clip((q.astype(float)-128)*rnd.uniform(.45,1.2)+rnd.uniform(110,190)+np.random.default_rng(rnd.randrange(9**9)).normal(0,rnd.uniform(1,9),q.shape),0,255).astype(np.uint8)
    q=cv2.imdecode(cv2.imencode('.jpg',q,[cv2.IMWRITE_JPEG_QUALITY,rnd.randint(18,70)])[1],0);return cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC)
def one(a):
    f,n=a;rnd=random.Random(f+str(n));out=[];bad=[]
    try:
        x=pymupdf.open(f);im=grid.page(x[n]);b=None
        for t in((0,) if im.shape[1]>im.shape[0]*1.05 else (90,270)):
            z=sheets.cells(im if t==0 else cv2.rotate(im,sheets.ROT[t]),True)
            if not z:continue
            c=sheets.lays(z[0]);g=max(c.values()) if c else 0
            if b is None or g>b[0]:b=(g,z)
        if not b or b[0]<4:return a,0,[],[]
        R,k,L,O,st=b[1];l=sheets.best(sheets.lays(R));_,i0,j=l;w=worse(st,rnd);g=0
        for (y,r),cr,bx in zip(R,L,O):
            v=sheets.right(r,i0,j,None)
            if not v:continue
            v,T,fi=v
            if T<20:continue
            g+=1;lab={i0+i:str(q) for i,q in enumerate(v)};lab[j]=str(T)
            for i in list(range(i0))+list(range(j+1,k)):
                if r[i][1]>.97 and re.fullmatch(r'\d{1,6}|\d{1,3}\(?[A-D]\)?',r[i][0]):lab[i]=r[i][0]
            for i,s in lab.items():
                if cr[i] is None:continue
                if len(s)>1 or r[i][0]!=s or r[i][1]<.9 or rnd.random()<.25:out.append((np.uint8(cr[i]*255),s))
                if len(s)>1 or rnd.random()<.3:
                    q=grid.cut(w,bx[i])
                    if q is not None and .6<q.shape[1]/cr[i].shape[1]<1.6:bad.append((np.uint8(q*255),s))
        return a,g,out,bad
    except Exception as e:return a,-1,[],[]
if __name__=='__main__':
    random.seed(5);J=[]
    for d in sys.argv[3].split(','):
        for f in sorted(f for f in glob.glob(B+f'f/{d}/*') if f.lower().endswith('.pdf')):
            try:n=len(pymupdf.open(f));J+=[(f,p) for p in random.sample(range(n),min(int(sys.argv[1]),n))]
            except Exception:pass
    A=[];W=[];c=collections.Counter()
    with Pool(4) as p:
        for a,g,o,w in p.imap_unordered(one,J,chunksize=2):c[a[0].split('/')[-2],'some' if g>0 else 'none' if g==0 else 'error']+=1;A+=o;W+=w
    random.shuffle(A);random.shuffle(W);m=int(sys.argv[4]);pickle.dump(A[:m]+W[:m],open(sys.argv[2],'wb'),4);print(len(J),'pages',len(A),len(W),dict(c),collections.Counter(len(t) for _,t in A).most_common(8))
