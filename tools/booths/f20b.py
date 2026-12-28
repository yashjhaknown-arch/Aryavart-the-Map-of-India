# Form 20 sheet of one assembly segment → booths and votes per column. every accepted row adds up to its own printed total, or is marked
import sys,re,collections,statistics as st
sys.path.insert(0,'work/b14')
from f20 import pages,clean,NU
import numpy as np
TOT=re.compile(r'total|VksVy|;ksx|dqy|योग|कुल|grand|postal|recorded',re.I)
def lines(ws):
    if any('|' in w[4] and len(w[4])>1 for w in ws):# table lines typed as |
        o=[]
        for w in ws:
            if '|' not in w[4]:o.append(w);continue
            z=(w[2]-w[0])/len(w[4])
            for m in re.finditer(r'[^|]+',w[4]):o.append((w[0]+m.start()*z,w[1],w[0]+m.end()*z,w[3],m.group()))
        ws=o
    L=[];ws=sorted(ws,key=lambda w:(w[1]+w[3])/2)
    if not ws:return []
    h=st.median(w[3]-w[1] for w in ws)
    for w in ws:
        c=(w[1]+w[3])/2
        if L and abs(L[-1]['y']-c)<=.42*max(5,min(h,w[3]-w[1])):l=L[-1];l['w'].append(w);l['y']+=(c-l['y'])/len(l['w'])
        else:L.append(dict(y=c,w=[w]))
    for l in L:
        l['w'].sort();q=[(w,clean(w[4])) for w in l['w']]
        l['n']=[(w[0],w[2],int(c)) for w,c in q if NU.match(c)];l['o']=[w for w,c in q if not NU.match(c)]
    return L
def hit(a,b):# do two sets of numbers stand over each other
    return any(p[0]<q[1]+.5 and q[0]<p[1]+.5 for p in a for q in b)
def join(L):# parts of one row that were printed a little higher or lower
    F=[l for l in L if len(l['n'])>=5];d=[b['y']-a['y'] for a,b in zip(F,F[1:])];p=st.median(d) if len(d)>2 else 0
    if not p:return L
    out=[]
    for l in L:
        if out and l['n'] and out[-1]['n'] and l['y']-out[-1]['y']<.62*p and not hit(l['n'],out[-1]['n']):
            m=out[-1];big=m if len(m['n'])>=len(l['n']) else l;m['n']=sorted(m['n']+l['n']);m['o']+=l['o'];m['y']=big['y'];continue
        out.append(dict(l))
    return out
def best(R):# (columns, first, end, total): the columns first…end add up to the total; one or two columns (NOTA, rejected) may stand between
    C=collections.Counter()
    for r in R:
        v=[a[2] for a in r['n']];n=len(v)
        for s in(0,1,2,3,4):
            a=0
            for e in range(s,n):
                if e-s>=2 and a>0:
                    for t in(e,e+1,e+2):
                        if t<n and v[t]==a and not(t>e and v[e]==0 and t==e+1 and False):C[(n,s,e,t)]+=1
                a+=v[e]
    return C
def pick(C):# the most frequent; among equals the one with the most candidate columns
    m=max(C.values());return max((x for x in C if C[x]>=.985*m),key=lambda x:(x[2]-x[1],C[x]))
def cols(R,n):
    G=[r['n'] for r in R if len(r['n'])==n]
    return [(st.median(g[j][0] for g in G),st.median(g[j][1] for g in G)) for j in range(n)] if G else None
def fit(r,C):# numbers of a row laid into the columns by place
    v=[None]*len(C)
    for a,b,x in r['n']:
        k=min(range(len(C)),key=lambda j:min(abs((a+b)/2-(C[j][0]+C[j][1])/2),abs(b-C[j][1]),abs(a-C[j][0])))
        if v[k] is not None:return None
        v[k]=x
    return v
def heads(L):# the line that numbers the columns is no booth
    return [r for r in L if not(len(r['n'])>=4 and all(b[2]-a[2]==1 for a,b in zip(r['n'],r['n'][1:])))]
def sheet(f,want=None,nota=True):# want: official number of candidates
    P0=[join(lines(ws)) for ws in pages(f)];PG=[heads(L) for L in P0];R=[(p,r) for p,L in enumerate(PG) for r in L if len(r['n'])>=4]
    if not R:return dict(f=f,rows=[],n=0,why='no text')
    C=best([r for _,r in R])
    if not C:return dict(f=f,rows=[],n=len(R),why='no sums',P=P0)
    # shapes that agree on the number of candidate columns
    K=collections.defaultdict(collections.Counter)
    for (n,s,e,t),c in C.items():K[n][(n,s,e,t)]=c
    P1={};W=collections.Counter()
    for n,c in K.items():
        m=max(c.values());g=[x for x in c if c[x]>=.985*m]
        P1[n]=next((x for w in(((want,want+1) if nota else (want,)) if want else ()) for x in sorted(g,key=lambda x:(x[1],-c[x])) if x[2]-x[1]==w),None) or pick(c)
    for n,x in P1.items():W[x[2]-x[1]]+=C[x]
    k=W.most_common(1)[0][0]
    if want:
        for w in((want,want+1) if nota else (want,)):
            if W[w]>=.5*W[k]:k=w;break
    top=max(C.values());SH=sorted((x for x in C if x[2]-x[1]==k and C[x]>=max(2,.02*top)),key=lambda x:(-round(C[x]/top*3),x[1],-C[x]))
    out=[];bad=[]
    for p,L in enumerate(PG):
        Lr=[r for r in L if len(r['n'])>=4];Cp=best(Lr);tp=max((Cp[x] for x in Cp if x[2]-x[1]==k),default=1);sh=sorted((x for x in Cp if x[2]-x[1]==k),key=lambda x:(-round(Cp[x]/tp*3),x[1],-Cp[x]))[:4] or SH
        if not sh:continue
        n,s,e,t=sh[0];cc=cols(Lr,n) or cols([r for _,r in R],n)
        for r in Lr:
            v=[a[2] for a in r['n']];lab=' '.join(w[4] for w in r['o']);ok=False
            for (n2,s2,e2,t2) in sh+SH:
                if len(v)==n2 and sum(v[s2:e2])==v[t2]:ok=True;row=(v[:s2],v[s2:e2],v[t2],v[e2:t2]+v[t2+1:],0);break
            if not ok and cc and len(v)<=n+1:
                w=fit(r,cc)
                if w and w[t] is not None and sum(x or 0 for x in w[s:e])==w[t] and sum(x is not None for x in w[s:e])>=.4*k:ok=True;row=(w[:s],[x or 0 for x in w[s:e]],w[t],[x or 0 for x in w[e:t]+w[t+1:]],1)
            if ok:out.append(dict(p=p,y=r['y'],h=row[0],v=row[1],t=row[2],e=row[3],fix=row[4],lab=lab,x0=r['n'][0][0]))
            else:bad.append(dict(p=p,y=r['y'],v=v,lab=lab,w=fit(r,cc) if cc and len(v)<=n+1 else None,st=(n,s,e,t)))
    return dict(f=f,rows=out,bad=bad,k=k,n=len(R),pages=len(PG),SH=SH[:3],P=P0)
def booths(D):# without the lines of totals: they carry no serial number, or equal the sum of the lines before them
    R=sorted(D['rows'],key=lambda r:(r['p'],r['y']));B=[];T=[]
    if not R:return B,T
    H=collections.Counter(len(r['h']) for r in R).most_common(1)[0][0];med=st.median(r['t'] for r in R);seen={}
    # the head column that counts up
    def up(c):
        q=[r['h'][c] for r in R if len(r['h'])>c and r['h'][c] is not None];return sum(1 for a,b in zip(q,q[1:]) if 0<b-a<=3)/max(1,len(q)-1)
    c=max(range(H),key=lambda c:(round(up(c),2),c)) if H else None;pg=None
    for r in R:
        v=np.array(r['v']);t=int(v.sum());ps=r['h'][c] if c is not None and len(r['h'])==H else None
        if pg!=r['p']:pg=r['p'];run=np.zeros(D['k'],int);n=0
        tot=False
        if t>0 and n>1 and (v==run).all():tot=True
        elif len(B)>1 and t>0 and (v==np.sum([b['v'] for b in B],0)).all():tot=True
        elif t>2600:tot=True
        elif t>1.7*med and n>1 and .5*run.sum()<=t<=1.05*run.sum() and (H and (ps is None) or TOT.search(r['lab']) or t>1700):tot=True
        elif H and ps is None and (TOT.search(r['lab']) or t>1.7*med or r['x0']>0 and len(r['h'])<H and t>1500):tot=True
        elif TOT.search(r['lab']) and t>1.7*med and n>1:tot=True
        if tot:T.append(r);continue
        k=(ps,tuple(r['v']))
        if ps is not None and t>0 and k in seen:continue
        seen[k]=1;r['ps']=ps;B.append(r);run+=v;n+=1
    return B,T
def plain(D):# a sheet that prints no total: the usual number of columns, first one the serial number
    R=[(p,r) for p,L in enumerate(D) for r in L if len(r['n'])>=4];N=collections.Counter(len(r['n']) for _,r in R);n=N.most_common(1)[0][0];out=[]
    for p,r in R:
        v=[a[2] for a in r['n']]
        if len(v)==n and v[1:]!=list(range(2,n+1)) and v[:3]!=[1,2,3]:out.append(dict(p=p,y=r['y'],h=[v[0]],v=v[1:],t=sum(v[1:]),e=[],fix=2,lab=' '.join(w[4] for w in r['o']),x0=r['n'][0][0]))
    return out,n-1
