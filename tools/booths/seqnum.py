# booth numbers from everything that stands in front of a row (number, "58A", "13A-Town", "38-A", ward numbers beside it): the choice that counts up best from row to row.
# seqnum.py KEY [all] → par_KEY.pkl; only seats with missing, doubled or falling numbers, "all" for every seat
import sys,re,pickle,collections;S='work/b14/';sys.path.insert(0,S)
from f20 import pages
K=sys.argv[1];P=pickle.load(open(S+f'par_{K}.pkl','rb'));import os
def key(x):
    if x is None:return None
    m=re.match(r'0*(\d+)([A-Z]?)',str(x));return (int(m[1]),m[2]) if m and int(m[1]) else None
def cost(a,b):# from one booth number to the next
    if b==(a[0]+1,''):return 0
    if b[0]==a[0] and b[1] and (not a[1] and b[1]=='A' or a[1] and ord(b[1])==ord(a[1])+1):return .05
    if b[0]==a[0]+1 and b[1]=='A':return 1.2
    if b[0]>a[0]:return 1.2+min(4,.25*(b[0]-a[0]))
    return 9
ch=0;left=[];n0=n1=0
for a in sorted(P):
    d=P[a]
    if not d or not d.get('B'):continue
    B=sorted(d['B'],key=lambda b:(b['p'],b['y']));k=[key(b.get('ps')) for b in B];no=sum(x is None for x in k);du=len(k)-no-len({x for x in k if x});fall=sum(1 for x,y in zip(k,k[1:]) if x and y and y<=x);n0+=no+du
    if not(no or du or fall) and 'all' not in sys.argv:continue
    W=None;f=S+f'f/{K}/'+(d.get('f') or f'{a}.pdf')
    if os.path.exists(f):
        try:W=[p for p in pages(f)]
        except Exception:W=None
    C=[]
    for i,b in enumerate(B):
        c={}
        def add(n,l,w):
            n=int(n)
            if 0<n<1000 and (n,l) not in c:c[(n,l)]=w
        if k[i]:add(*k[i],.0)
        for x in b['h']:
            m=re.match(r'0*(\d{1,3})([A-Ea-e]?)$',str(x));m and add(m[1],m[2].upper(),.1)
        l=(b.get('lab') or '').strip();m=re.match(r'0*(\d{1,3})\s*[-/ ]?\s*\(?([A-Ea-e])\)?(?![A-Za-z])',l)
        if m:add(m[1],m[2].upper(),0)
        m=re.match(r'0*(\d{1,3})(?!\d)',l)
        if m:add(m[1],'',.15)
        m=re.match(r'\(?([A-E])\)?(?![A-Za-z])',l)
        if m:
            for x in b['h'][:1]:str(x).isdigit() and add(x,m[1],0)
        if W and b['p']<len(W) and k[i] is None:
            p=W[b['p']];ys=[q['y'] for q in B if q['p']==b['p']];pi=min([y-x for x,y in zip(ys,ys[1:]) if y-x>4] or [16]);g=sorted((q for q in p if abs((q[1]+q[3])/2-b['y'])<.62*pi+1),key=lambda q:q[0])
            for q in g[:9]:
                m=re.match(r'0*(\d{1,3})\s*[-/]?\s*\(?([A-Ea-e])?\)?(?![A-Za-z0-9])',q[4].strip())
                if m:add(m[1],(m[2] or '').upper(),.3)
        if i and i+1<len(B) and k[i-1] and k[i+1] and k[i+1][0]==k[i-1][0]+2:add(k[i-1][0]+1,'',.4)
        C.append(list(c.items())+[(None,2.6)])
    # best chain; an unknown row keeps the last known number
    D={(None,0):(0,[])};
    for c in C:
        N={}
        for (last,_),(s,path) in D.items():
            for x,w in c:
                z=s+w+(cost(last,x) if last and x else 0 if x is None else .02*x[0]);kk=(x or last,0)
                if kk not in N or z<N[kk][0]:N[kk]=(z,path+[x])
        D=dict(sorted(N.items(),key=lambda t:t[1][0])[:60])
    s,path=min(D.values(),key=lambda t:t[0]);seen=set()
    for b,x in zip(B,path):
        if x in seen:x=None
        if x:seen.add(x)
        n=None if x is None else x[0] if not x[1] else f'{x[0]}{x[1]}'
        if b.get('ps')!=n:ch+=1
        b['ps']=n;b['h']=[n] if n is not None else []
    d['B']=B;r=sum(x is None for x in path)
    if r:left.append((a,r))
    n1+=r
pickle.dump(P,open(S+f'par_{K}.pkl','wb'),4);print(K,'missing or doubled before',n0,'changed',ch,'still missing',n1,left[:14])
