# sheets of which few rows could be proven, read again with the official number of candidates in hand: wanted.py KEY [share] [n,n] [-z: a dash means 0] → par_KEY.pkl
import sys;sys.path.insert(0,'work/ocr');sys.path.insert(0,'work/b14')
import sheets,pickle,pymupdf,glob,os,warnings,re,shutil
from multiprocessing import Pool
if __name__=='__main__':
    import off
    warnings.filterwarnings('ignore');pymupdf.TOOLS.mupdf_display_errors(False);zr='-z' in sys.argv;sys.argv=[x for x in sys.argv if x!='-z'];K=sys.argv[1];SH=float(sys.argv[2]) if len(sys.argv)>2 else .6;N=set(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 else None
    B=sheets.B;PK=B+f'par_{K}.pkl';P=pickle.load(open(PK,'rb'));st=off._N[K[:2]];yy=int('20'+K[2:4]);OF=off.AE if (yy not in(2009,2014,2019,2024) or 'v' in K[4:]) else off.GE
    import json;LS={i:c for i,n,c,*_ in json.load(open(B+'../booth/acpoly.json'))} if OF is off.GE else None
    F=[f for f in sorted(glob.glob(B+f'f/{K}/*')) if f.lower().endswith('.pdf') and not os.path.islink(f) or os.path.islink(f) and f.lower().endswith('.pdf')];S=[];seen=set()
    for f in F:
        n=sheets.num(f)
        if n in seen or N and n not in N:continue
        seen.add(n);d=P.get(n);o=OF.get((st,yy,LS.get(f'{K[:2]}-{n}') if LS else n,'0'));w=sum(1 for c in o if c[1]!='NOTA') if o else 0
        if not w or w<2:continue
        a,b=(len(d['B']),len(d['bad'])) if d else (0,0)
        if N or a<SH*(a+b) or a<20 or d and d['k'] and d['k'] not in(w,w+1):sheets.WANT[n]=w;S.append((os.path.getsize(f),f,n,a));zr and sheets.ZERO.add(n)
    S.sort(reverse=True);print(K,'to read again',len(S),flush=True);G=[]
    with Pool(4) as q:
        for f,d in q.imap_unordered(sheets.one,[s[1] for s in S],chunksize=1):
            n=sheets.num(f)
            try:sheets.twice(d);sheets.tail(d);sheets.number(d,n)
            except Exception:pass
            d['f']=f.split('/')[-1];o=P.get(n);a=len(o['B']) if o else 0;w=sheets.WANT[n];good=not o or not o['k'] or o['k'] in(w,w+1)
            if len(d['B'])>a or not good and len(d['B'])>=.4*a and d['k'] in(w,w+1):G.append((n,a,len(d['B']),len(d['bad']),d['k'],w));P[n]=d
    if not os.path.exists(B+f'par_{K}_w0.pkl'):shutil.copy(PK,B+f'par_{K}_w0.pkl')
    pickle.dump(P,open(PK,'wb'),4);print('better',len(G),'seats (number, before, now, not proven, columns, candidates)',sorted(G))
