# big.py KEY width files…: sheets with very small print, read at (nearly) the full size of the scan; the better of the old and the new reading per file stays → par_KEYb.pkl
import sys,pickle,grid,sheets,os,json,warnings;warnings.filterwarnings('ignore')
from multiprocessing import Pool
S='work/b14/'
def go(x):
    f,w=x;grid.W=w
    try:r=sheets.one(f)
    except Exception as e:return f,w,None,repr(e)[:80]
    return f,w,r,''
if __name__=='__main__':
    K,w=sys.argv[1],[int(x) for x in sys.argv[2].split(',')];J=[(S+f'f/{K}/{n}.pdf',q) for q in w for n in sys.argv[3:]]
    g=S+f'par_{K}b.pkl';P=pickle.load(open(g,'rb')) if os.path.exists(g) else {}
    with Pool(3) as p:
        for f,w,r,e in p.imap_unordered(go,J):
            i=int(os.path.basename(f)[:-4]);d=r[1] if isinstance(r,tuple) else r
            print(i,w,'booths',len(d['B']) if d else None,'bad',len(d['bad']) if d else None,'k',d and d['k'],'un',d and d['un'],e,flush=True)
            if d and (i not in P or len(d['B'])>len(P[i]['B'])):P[i]=d;pickle.dump(P,open(g,'wb'),4)# kept after every file
