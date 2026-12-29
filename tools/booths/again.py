# reads the weaker seats of a set once more: again.py KEY [share] → par_KEY.pkl, only where more booths add up
import sys;sys.path.insert(0,'work/ocr')
import sheets,pickle,pymupdf,glob,re,collections
from multiprocessing import Pool
pymupdf.TOOLS.mupdf_display_errors(False);K=sys.argv[1];lo=float(sys.argv[2]) if len(sys.argv)>2 else .985
def job(a):
    n,F=a;b=None
    for f in F:
        g,d=sheets.one(f)
        if d.get('B'):sheets.twice(d);sheets.tail(d);sheets.number(d,n);d['f']=f.split('/')[-1]
        if b is None or len(d.get('B',[]))>len(b.get('B',[])):b=d
    return n,b
if __name__=='__main__':
    PK=sheets.B+f'par_{K}.pkl';P=pickle.load(open(PK,'rb'));S={}
    for l in open(sheets.B+f'mt_{K}.log'):
        m=re.match(r'\s+(\d+) (.*?) ([\d.]+) \[',l)
        if m:S[int(m[1])]=float(m[3])
    F=collections.defaultdict(list)
    for f in sorted(glob.glob(sheets.B+f'f/{K}/*.[pP][dD][fF]')):F[sheets.num(f)].append(f)
    W=[n for n in F if not (lo<=S.get(n,0)<=1.02) or len((P.get(n) or {}).get('bad',[]))>8];print(K,'again',len(W),'seats',flush=True);up=0;o=[]
    with Pool(3) as po:
        for n,d in po.imap_unordered(job,[(n,F[n]) for n in W],chunksize=1):
            a=len((P.get(n) or {}).get('B',[]));b=len(d.get('B',[]))
            if b>a or b==a and len(d['bad'])<len((P.get(n) or {}).get('bad',[])):P[n]=d;up+=b-a;o.append((n,a,b));pickle.dump(P,open(PK+'.new','wb'),4)
    pickle.dump(P,open(PK,'wb'),4);print(K,'more booths',up,'in',len(o),sorted(o,key=lambda x:x[1]-x[2])[:40])
