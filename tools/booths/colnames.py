# Reads the names printed over the columns of scanned sheets and compares them with the candidates the columns were given to.
# colnames.py KEY PART/PARTS [lowest share, highest share | n,n,…]  → nm_KEY_PART.pkl {seat: {column: (text, likeness to every candidate)}}
import os,sys;os.environ.update(OMP_NUM_THREADS='1');sys.path[:0]=['work/ocr/lib','work/b14']
import pickle,re,glob,warnings,numpy as np,pymupdf
from rapidfuzz import fuzz
from PIL import Image
warnings.filterwarnings('ignore');pymupdf.TOOLS.mupdf_display_errors(False);B='work/b14/'
from rapidocr_onnxruntime import RapidOCR
def engine():
    import onnxruntime as ort
    o=ort.SessionOptions;i=ort.InferenceSession.__init__
    def one(self,path,sess_options=None,**k):
        s=sess_options or o();s.intra_op_num_threads=1;s.inter_op_num_threads=1;return i(self,path,sess_options=s,**k)
    ort.InferenceSession.__init__=one;return RapidOCR()
nz=lambda s:re.sub(' +',' ',re.sub('[^a-z ]',' ',s.lower())).strip()
def file(k,n):
    q=B+f'f/{k}/'+str((PP.get(n) or {}).get('f') or f'{n}.pdf')
    return q if os.path.exists(q) else next((f for f in glob.glob(B+f'f/{k}/*.pdf') if re.findall(r'\d+',os.path.basename(f))[-1:]==[str(n)]),None)
def words(E,i):
    r,_=E(np.array(i));return [(float(np.mean([p[0] for p in b])),float(np.mean([p[1] for p in b])),t,max(p[0] for p in b)-min(p[0] for p in b),max(p[1] for p in b)-min(p[1] for p in b)) for b,t,s in (r or [])]
def like(t,c):
    a,b=nz(t),nz(re.sub(r'\(.*?\)','',c));x=b.split()
    if not a or not b:return 0
    return max(fuzz.ratio(a.replace(' ',''),b.replace(' ','')),fuzz.token_sort_ratio(a,b),.97*fuzz.partial_ratio(a.replace(' ',''),b.replace(' ','')) if min(len(a),len(b))>7 else 0)
def read(E,f,rows,of,k):
    d=pymupdf.open(f);best=(0,None)
    for pg in sorted({r['p'] for r in rows})[:3]:
        R=[r for r in rows if r['p']==pg and len(r['v'])==k][:9]
        if len(R)<3:continue
        p=d[pg]
        for rot in (0,90,270,180):
            s=1750/max(p.rect.width,p.rect.height);x=p.get_pixmap(matrix=pymupdf.Matrix(s,s));i=Image.frombytes('RGB',(x.width,x.height),x.samples)
            if rot:i=i.rotate(-rot,expand=True)
            i=i.crop((0,0,i.width,int(i.height*(.62 if i.width>i.height else .5))));W=words(E,i);N=[(a,b,int(re.sub('[^0-9]','',t))) for a,b,t,w,h in W if re.fullmatch(r'[\d .,|]{1,6}',t) and re.sub('[^0-9]','',t)]
            # the columns lie where the known votes of the first booths stand
            X=[[] for _ in range(k)];top=1e9;hit=0
            for r in R:
                big=[(j,v) for j,v in enumerate(r['v']) if v>39];tot=[q for q in N if q[2]==r['t']]
                for q in tot:
                    L=[w for w in N if abs(w[1]-q[1])<14+.035*abs(w[0]-q[0]) and w[0]<q[0]];got=[]
                    for j,v in big:
                        c=[w for w in L if w[2]==v]
                        if len(c)==1:got.append((j,c[0]))
                    if len(got)>=max(1,min(2,len(big))) and all(a[1][0]<b[1][0] for a,b in zip(got,got[1:])):
                        hit+=1;top=min(top,q[1])
                        for j,w in got:X[j].append(w[0])
                        for j,v in enumerate(r['v']):
                            if v<=39:
                                c=[w for w in L if w[2]==v and all((w[0]>g[1][0])==(j>g[0]) for g in got)]
                                if len(c)==1:X[j].append(c[0][0])
                        X[-1]and None;break
            if hit<2:continue
            C=[float(np.median(x)) if x else None for x in X];kn=[(j,c) for j,c in enumerate(C) if c is not None]
            if len(kn)<2:continue
            C=[c if c is not None else float(np.interp(j,[a for a,_ in kn],[b for _,b in kn])) if kn[0][0]<j<kn[-1][0] else None for j,c in enumerate(C)]
            g=np.median([(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(kn,kn[1:])]);H=[w for w in W if w[1]<top-6 and re.search('[A-Za-z]{2}',w[2])];o={}
            for j,c in enumerate(C):
                if c is None:continue
                t=sorted([w for w in H if abs(w[0]-c)<.5*g and w[3]<1.45*g and top-w[1]<430],key=lambda w:(round(w[1]/14),w[0]) if w[4]<2.2*w[3] else (w[0],w[1]));t=' '.join(w[2] for w in t[-9:])
                o[j]=(t,[round(like(t,q[0])) for q in of])
            sc=sum(max(v[1] or [0])>=72 for v in o.values())
            if sc>best[0]:best=(sc,o)
            if sc>=.5*k:return o
            if hit>=3:break # upright, but the names are not on this page
    return best[1]
if __name__=='__main__':
    k=sys.argv[1];a,b=map(int,sys.argv[2].split('/'));M=pickle.load(open(B+f'mt_{k}.pkl','rb'));P=PP=pickle.load(open(B+f'par_{k}.pkl','rb'));E=engine();L=[]
    w=sys.argv[3:];only=set(map(int,w[0].split(','))) if len(w)==1 else None;lo,hi=map(float,w) if len(w)==2 else (.34,.972)
    for n,d in sorted(M.items(),key=lambda t:str(t[0])):
        t=sum(c[2] for c in d['of'])
        if not d['map'] or not P.get(n) or (n not in only if only else not lo<=sum(d['T'])/max(1,t)<=hi):continue
        L.append(n)
    O={}
    for n in L[a::b]:
        f=file(k,n)
        if not f:continue
        try:O[n]=read(E,f,P[n]['B'],M[n]['of'],P[n]['k'])
        except Exception as e:O[n]=None;print(n,repr(e)[:90])
        pickle.dump(O,open(B+f'nm_{k}_{a if not only else sorted(only)[0]+1000}.pkl','wb'),4)
    print(k,'part',a,'seats',len(O),'read',sum(1 for v in O.values() if v))
