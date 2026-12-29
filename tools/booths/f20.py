# reads the text layer of a Form 20 sheet: every number with its place on the page → rows of one polling station each.
# the column of valid votes is the one that equals the sum of the columns before it; rows that do not add up are kept apart
import subprocess,re,collections,sys,html,statistics as st
WR=re.compile(r'<word xMin="([\d.eE+-]+)" yMin="([\d.eE+-]+)" xMax="([\d.eE+-]+)" yMax="([\d.eE+-]+)">(.*?)</word>')
TURN=[lambda a,b,c,d:(a,b,c,d),lambda a,b,c,d:(b,-c,d,-a),lambda a,b,c,d:(-d,a,-b,c),lambda a,b,c,d:(-c,-d,-a,-b)]
def counts(W):# does the first or second number of the rows count up by one
    q=[]
    for y,l in rows(W):
        v=[clean(w[4]) for w in l];v=[int(x) for x in v if NU.match(x)]
        if len(v)>=6:q.append(v[:2])
    return max(sum(1 for a,b in zip(q,q[1:]) if b[c]-a[c]==1) for c in(0,1))/max(8,len(q)) if len(q)>3 else 0
def turned(O):# pages → words, upright: of the four ways a page can lie, the one in which the booths count up from top to bottom
    A=[[max(0,counts([(*TURN[k](*w[:4]),w[4]) for w in W])) for k in range(4)] for W in O];S=[sum(a[k] for a in A) for k in range(4)];c=max(range(4),key=lambda k:S[k])
    for W,a in zip(O,A):
        k=max(range(4),key=lambda k:a[k]+(.25 if k==c else 0));yield W if not k else [(*TURN[k](*w[:4]),w[4]) for w in W]
def pages(f):
    with open(f,'rb') as h:m=h.read(4)
    if m==b'\x28\xb5\x2f\xfd':# a sheet that Orgpedia has already turned into words
        import zstandard,json
        j=json.loads(zstandard.ZstdDecompressor().decompress(open(f,'rb').read(),max_output_size=400000000))
        O=[]
        for p in j['pages']:
            z=72/(p.get('dpi') or 300);O.append([(w['bbox'][0]*z,w['bbox'][1]*z,w['bbox'][2]*z,w['bbox'][3]*z,w['text']) for w in p['words'] if w.get('text')])
        yield from turned(O);return
    t=subprocess.run(['pdftotext','-bbox',f,'-'],capture_output=True,timeout=120).stdout.decode('utf8','replace')
    for p in t.split('<page ')[1:]:
        o=[(float(a),float(b),float(c),float(d),html.unescape(w)) for a,b,c,d,w in WR.findall(p)]
        if sum(w[4]=='-' for w in o)>max(12,.08*sum(w[4].isdigit() for w in o)):o=[(*w[:4],'0') if w[4]=='-' else w for w in o]# a dash stands for no votes
        if f.endswith('/rj09/141.pdf'):o=[(2000-d,a,2000-b,c,w) for a,b,c,d,w in o]# printed with rows and columns exchanged
        yield o
NU=re.compile(r'^\d{1,7}$')
def clean(w):
    w=w.replace(',','').strip("'`|.:;")
    return w
def rows(ws):# words of a page → lines: [(y,[words sorted by x])]
    ws=sorted(ws,key=lambda w:(w[1]+w[3])/2);L=[];h=st.median([w[3]-w[1] for w in ws]) if ws else 8
    for w in ws:
        c=(w[1]+w[3])/2
        if L and abs(L[-1][0]-c)<=.42*max(6,min(h,w[3]-w[1])):L[-1][1].append(w);n=len(L[-1][1]);L[-1][0]+=(c-L[-1][0])/n
        else:L.append([c,[w]])
    return [(y,sorted(l)) for y,l in L]
def read(f):
    P=[];txt=[]
    for pg in pages(f):
        L=rows(pg);R=[];lone=[]
        for y,l in L:
            q=[(w,clean(w[4])) for w in l];nums=[(w,int(c)) for w,c in q if NU.match(c)];oth=[w for w,c in q if not NU.match(c)]
            if len(nums)>=4:R.append(dict(y=y,n=nums,o=oth))
            elif len(nums)==1 and len(l)==1:lone.append((y,nums[0]))
            else:txt.append((len(P),y,l))
        P.append((R,lone))
    return P,txt
def shape(P):# (first candidate column, column of the total) that adds up in most rows
    C=collections.Counter();T=collections.Counter()
    for R,_ in P:
        for r in R:
            v=[n for _,n in r['n']];T[len(v)]+=1
            for s in(0,1,2,3):
                a=0
                for t in range(s,len(v)):
                    if t-s>=2 and v[t]==a and a>0:C[(len(v),s,t)]+=1
                    a+=v[t]
    return C,T
if __name__=='__main__':
    for f in sys.argv[1:]:
        P,txt=read(f);C,T=shape(P);print(f,'pages',len(P),'rows by length',T.most_common(4),'adds up',C.most_common(4))
