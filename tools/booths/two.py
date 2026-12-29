# sheets whose digits run into the lines: every cell read twice, with the line and without it; a row is taken in the one mixture that adds up. two.py KEY
import sys;sys.path[:0]=['work/ocr/lib','work/ocr','work/b14']
import sheets,grid,pickle,glob,itertools,json,warnings,pymupdf,collections
from multiprocessing import Pool
_c=sheets.cells;val=sheets.val;W0=[0]
def cells2(im,keep=False,loose=False):
    A=[]
    for w in(0,7):
        grid.WIDE=w
        try:x=_c(im,keep=False,loose=loose)
        except Exception:x=None
        grid.WIDE=0
        if x:A.append(x)
    if len(A)<2 or A[0][1]!=A[1][1] or len(A[0][0])!=len(A[1][0]):return A[0] if A else None
    k=A[0][1];o=[]
    for (y,p),(_,q) in zip(A[0][0],A[1][0]):
        best=None
        for a in(1,0,2):
            for W in(W0[0],W0[0]+1):
                j=a+W
                if j>=k or best:continue
                D=[i for i in range(a,j+1) if p[i][0]!=q[i][0]];D.sort(key=lambda i:abs(p[i][1]-q[i][1]))
                if len(D)>9:continue
                H=[]
                for m in itertools.product((0,1),repeat=len(D)):
                    r=[q[i] if i in D and m[D.index(i)] else p[i] for i in range(k)];v=[val(t) for t in r[a:j+1]]
                    if None in v[:-1] and sum(x is None for x in v[:-1])<=1:v=[0 if x is None else x for x in v]
                    if None not in v and v[-1]>=20 and sum(v[:-1])==v[-1]:H.append((sum(r[i][1] for i in D),[t if t[0] else ('0',.5,[]) for t in r[:j+1]]+r[j+1:]))
                if H:
                    H.sort(key=lambda t:-t[0])
                    if len(H)==1 or H[0][0]-H[1][0]>.15:best=H[0][1]
        o.append((y,best or [a if a[1]>=b[1] and a[0]!='' or b[0]=='' else b for a,b in zip(p,q)]))
    return o,k
def one(f):
    W0[0]=sheets.WANT.get(sheets.num(f),0);sheets.cells=cells2 if W0[0] else _c;return sheets.one(f)
if __name__=='__main__':
    import off
    warnings.filterwarnings('ignore');pymupdf.TOOLS.mupdf_display_errors(False);K=sys.argv[1];B=sheets.B;st=off._N[K[:2]];yy=int('20'+K[2:4]);OF=off.AE if (yy not in(2009,2014,2019,2024) or 'v' in K[4:]) else off.GE;LS={i:c for i,n,c,*_ in json.load(open(B+'../booth/acpoly.json'))} if OF is off.GE else None
    P=pickle.load(open(B+f'par_{K}.pkl','rb'));F=sorted(glob.glob(B+f'f/{K}/*.pdf'))
    for f in F:
        n=sheets.num(f);o=OF.get((st,yy,LS.get(f'{K[:2]}-{n}') if LS else n,'0'));w=sum(1 for c in o if c[1]!='NOTA') if o else 0
        if w>1:sheets.WANT[n]=w
    G=[]
    with Pool(4) as p:
        for f,d in p.imap_unordered(one,F,chunksize=1):
            n=sheets.num(f);sheets.twice(d);sheets.tail(d);sheets.number(d,n);d['f']=f.split('/')[-1];a=len(P[n]['B']) if P.get(n) else 0
            G.append((n,a,len(d['B']),len(d['bad'])))
            if len(d['B'])>a:P[n]=d
    pickle.dump(P,open(B+f'par_{K}.pkl','wb'),4);print(K,'seat, before, now, not proven',sorted(G),'booths',sum(len(d['B']) for d in P.values()))
