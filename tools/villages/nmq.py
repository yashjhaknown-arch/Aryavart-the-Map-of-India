# English dictionary words inside persons' names of the village files
import sys,re,json,gzip,struct,glob,collections,tarfile
from multiprocessing import Pool
B='./';sys.path.insert(0,B);sys.argv=['x',B];import pk
def words():
    b=tarfile.open(B+'words/english-words-2.0.1.tar.gz').extractfile('english-words-2.0.1/english_words/data/gcide_alpha_lower.pickle').read();o=set();i=0
    while True:
        i=b.find(b'\x8c',i)
        if i<0:break
        l=b[i+1];w=b[i+2:i+2+l]
        if 2<l<20 and w.isalpha() and w.islower():o.add(w.decode());i+=2+l
        else:i+=1
    return o
def head(p):
    for i,s in enumerate(json.load(open(p))):
        if isinstance(s,str) and len(s)>20:
            z=gzip.decompress(pk.dec(s));l=struct.unpack('<I',z[:4])[0];yield i,json.loads(z[4:4+l])
def persons(o):
    # every string that stands where a person's name stands
    if isinstance(o,list):
        if len(o)>=3 and isinstance(o[0],int) and isinstance(o[1],str):yield o[1]
        elif len(o)>=3 and isinstance(o[0],str) and isinstance(o[1],str) and len(o[0])<5:yield o[1]
        for x in o:
            if isinstance(x,(list,dict)):yield from persons(x)
    elif isinstance(o,dict):
        for x in o.values():
            if isinstance(x,(list,dict)):yield from persons(x)
def f(p):
    c=collections.Counter()
    for i,J in head(p):
        s=J.get('st') or J.get('s') or ''
        for n in persons(J):
            for w in re.findall(r'[A-Za-z]{3,}',n):c[w.lower()]+=1
    return p,c
if __name__=='__main__':
    W=words();print('words',len(W))
    for i,J in head('./site/d/25.json'):print(i,list(J)[:40]);print(json.dumps(J,ensure_ascii=False)[:600]);break
    T=collections.Counter()
    with Pool(4) as q:
        for p,c in q.imap_unordered(f,sorted(glob.glob('./site/d/*.json'))):T+=c
    print('tokens',sum(T.values()),len(T));H=[(w,n) for w,n in T.items() if w in W];print('dictionary',len(H),sum(n for _,n in H))
    json.dump(dict(H),open(B+'nmq.json','w'))
