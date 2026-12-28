# whole-seat files → one file per assembly segment, by the number and name of the segment on each page: segs.py STATE IN OUT
import sys,re,glob,os,subprocess,json,collections
from multiprocessing import Pool
from rapidfuzz import fuzz
sys.path.insert(0,'work/b14')
import mt
st,IN,OUT=sys.argv[1:4];os.makedirs(OUT,exist_ok=True);G=collections.defaultdict(list)
for i,l in mt.LS.items():
    if i.startswith(st+'-'):G[l].append(int(i.split('-')[1]))
nz=lambda s:re.sub(r'[^a-z]','',re.sub(r'\((sc|st|gen)\)','',s.lower()))
def one(f):
    g=int(re.sub(r'\D','',os.path.basename(f)));P=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True).stdout.decode('utf8','replace').split('\f')[:-1];S=[];cur=None
    for i,t in enumerate(P):
        head='\n'.join([l for l in t.split('\n') if l.strip()][:16]);hit=None
        for m in re.finditer(r'(?:Assembly|Segment|Constituency)[^\n\d]{0,70}(?<!\d)(\d{1,3})\s*[-–.,:]?\s*[A-Za-z(]',head,re.I):
            if int(m.group(1)) in G[g]:hit=int(m.group(1));break
        if hit is None:# the line that names the segment, without its number
            for l in head.split('\n'):
                if re.search(r'name of.{0,40}(assembly|segment)',l,re.I):
                    c=[a for a in G[g] if nz(mt.NM[f'{st}-{a}']) in nz(l)]
                    if c:hit=max(c,key=lambda a:len(mt.NM[f'{st}-{a}']))
        for m in ([] if hit else re.finditer(r'(?<!\d)(\d{1,3})\s*[-–,.:/)(]*\s*((?:[A-Za-z][A-Za-z.\'’]*[ \-]*){1,4})',head)):
            a=int(m.group(1))
            if a in G[g]:
                n=nz(mt.NM[f'{st}-{a}']);q=nz(m.group(2))
                if len(q)>=3 and max(fuzz.partial_ratio(n,q),fuzz.ratio(n,q))>=78:hit=a;break
        if hit is None:
            # the name alone, spelled out next to the words segment or constituency
            h=nz(head);c=[a for a in G[g] if len(nz(mt.NM[f'{st}-{a}']))>4 and nz(mt.NM[f'{st}-{a}']) in h];pc=nz(PCN.get(f'{st}-ls-{g}',''));c=[a for a in c if nz(mt.NM[f'{st}-{a}'])!=pc]
            if len(c)==1:hit=c[0]
        if hit is not None and hit!=cur:S.append([hit,i,i]);cur=hit
        elif S:S[-1][2]=i
    out=[]
    for a,x,y in S:
        p=f'{OUT}/{a}.pdf'
        if os.path.exists(p):out.append(f'{a} twice');continue
        t=f'{OUT}/_{g}_{a}_%04d.pdf';subprocess.run(['pdfseparate','-f',str(x+1),'-l',str(y+1),f,t],capture_output=True);L=[z for z in (f'{OUT}/_{g}_{a}_{k+1:04d}.pdf' for k in range(x,y+1)) if os.path.exists(z)]
        if len(L)==1:os.replace(L[0],p)
        elif L:
            subprocess.run(['pdfunite',*L,p],capture_output=True);[os.remove(z) for z in L]
        out.append((a,y-x+1))
    return g,len(P),out,sorted(set(G[g])-{s[0] for s in S})
import json as _j
PCN={r[0] if isinstance(r,list) else k:(r[1] if isinstance(r,list) else r) for k,r in enumerate(_j.load(open('work/booth/site.json'))['lsn'])}
if __name__=='__main__':
    F=sorted(glob.glob(IN+'/*.pdf'),key=lambda f:int(re.sub(r'\D','',os.path.basename(f))))
    with Pool(4) as p:
        for r in p.imap(one,F):print(*r)
