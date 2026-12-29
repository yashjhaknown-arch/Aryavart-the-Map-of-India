# sheets that arrived later, four at a time: addpar.py KEY [number,number] → into par_KEY.pkl (without numbers: every file not read yet)
import sys;sys.path.insert(0,'work/ocr')
import sheets,pickle,pymupdf,glob,os,warnings
from multiprocessing import Pool
if __name__=='__main__':
    warnings.filterwarnings('ignore');pymupdf.TOOLS.mupdf_display_errors(False);k=sys.argv[1];p=sheets.B+f'par_{k}.pkl';P=pickle.load(open(p,'rb')) if os.path.exists(p) else {}
    F=sorted([f for f in glob.glob(sheets.B+f'f/{k}/*') if f.lower().endswith('.pdf')],key=sheets.num);W=set(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else None
    F=[f for f in F if (sheets.num(f) in W if W else sheets.num(f) not in P)];N=set()
    with Pool(4) as q:
        for i,(f,d) in enumerate(q.imap_unordered(sheets.one,F,chunksize=1)):
            n=sheets.num(f);sheets.twice(d);sheets.tail(d);sheets.number(d,n);d['f']=f.split('/')[-1];o=len((P.get(n) or {}).get('B',[]))
            if len(d['B'])>=o:P[n]=d;N.add(n)
            if i%20==19:pickle.dump(P,open(p+'.t','wb'),4);os.replace(p+'.t',p);print(i+1,'of',len(F),flush=True)
    pickle.dump(P,open(p+'.t','wb'),4);os.replace(p+'.t',p)
    print(k,'files',len(F),'taken',len(N),'seats now',len(P),'booths',sum(len(d['B']) for d in P.values()),'not proven',sum(len(d['bad']) for d in P.values()),'pages not read',sum(d.get('un',0) for d in P.values()))
