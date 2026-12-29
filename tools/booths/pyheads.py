# one file with all seats of a small state → one file per seat, by the name printed over each sheet: pyheads.py FILE KEY STATE
import sys;S='work/';sys.path[:0]=[S+'ocr/lib',S+'ocr']
import os;os.environ['OMP_NUM_THREADS']='1'
import cv2,numpy as np,pymupdf,re,json,pickle
from multiprocessing import Pool
from rapidfuzz import fuzz
f,k,st=sys.argv[1:4];AP=json.load(open(S+'booth/acpoly.json'));N={int(i.split('-')[1]):n for i,n,*_ in AP if i.split('-')[0]==st}
def norm(s):return re.sub(r'[^a-z]','',s.lower())
def one(n):
    global E
    if 'E' not in globals():
        from rapidocr_onnxruntime import RapidOCR
        E=RapidOCR(intra_op_num_threads=1);cv2.setNumThreads(1)
    pymupdf.TOOLS.mupdf_display_errors(False)
    with pymupdf.open(f) as d:p=d[n].get_pixmap(dpi=150,colorspace='gray');im=np.frombuffer(p.samples,np.uint8).reshape(p.h,p.w)
    h=im[:int(im.shape[0]*.33)];s=1500/h.shape[1];r,_=E(cv2.cvtColor(cv2.resize(h,None,fx=s,fy=s),cv2.COLOR_GRAY2BGR));T=' | '.join(q[1] for q in r or [] if float(q[2])>.4)
    m=re.search(r'(?i)(?:segment|constituency|name of the)[^|]{0,40}?[:.\s|]+([^|]{3,60})',T);c=[]
    for a,nm in N.items():
        q=max([fuzz.partial_ratio(norm(nm),norm(x)) for x in T.split('|') if len(norm(x))>=len(norm(nm))-1] or [0]);num=bool(re.search(r'(?<!\d)0?%d\s*[-–.:_]\s*[A-Z]'%a,T));c.append((q+4*num,a))
    return n,dict((a,q) for q,a in c),T[:200]
def path(R,A):# pages stand in the order of the seats: the best way through, a seat may be missing
    I=float('-inf');w=lambda d,a:max(0,d.get(a,0)-60);b={a:(w(R[0][1],a)-(5 if a!=A[0] else 0),[a]) for a in A}
    for n,d,T in R[1:]:
        c={}
        for i,a in enumerate(A):
            z=[(b[a][0]-1e-3,b[a][1])]+[(b[A[j]][0]-(0 if j==i-1 else 25*(i-1-j)),b[A[j]][1]) for j in range(max(0,i-3),i)];m=max(z,key=lambda x:x[0]);c[a]=(m[0]+w(d,a),m[1]+[a])
        b=c
    return max(b.values(),key=lambda x:x[0])[1]
if __name__=='__main__':
    H=S+f'b14/f/{k}_heads.pkl'
    if os.path.exists(H):R=pickle.load(open(H,'rb'))
    else:
        with pymupdf.open(f) as d:P=len(d)
        with Pool(3) as p:R=sorted(p.imap_unordered(one,range(P),chunksize=2))
        os.makedirs(S+'b14/f',exist_ok=True);pickle.dump(R,open(H,'wb'))
    W=[];last=None
    for n,d,T in R:# a name that can be read decides; a page without one belongs to the page before
        t=sorted(d,key=lambda a:-d[a])[:2];last=t[0] if d[t[0]]>=86 and d[t[0]]-d[t[1]]>=6 else last or t[0];W.append(last)
    G={};o=S+f'b14/f/{k}/';os.makedirs(o,exist_ok=True);[os.remove(o+x) for x in os.listdir(o)]
    for (n,d,T),a in zip(R,W):
        G.setdefault(a,[]).append(n);t=max(d,key=d.get)
        if d[t]>90 and t!=a:print('  page',n,'given',a,round(d.get(a,0)),'but reads',t,round(d[t]),T[-80:])
    with pymupdf.open(f) as d:
        for a,q in G.items():
            w=pymupdf.open();[w.insert_pdf(d,from_page=n,to_page=n) for n in q];w.save(o+f'{a}.pdf')
    print(k,len(R),'pages',len(G),'seats',{a:len(q) for a,q in G.items()},'missing',[a for a in N if a not in G],flush=True)
