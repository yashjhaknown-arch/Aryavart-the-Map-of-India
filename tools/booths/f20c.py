# other layouts of Form 20: NOTA not printed, table cut into two parts, candidates in lines and booths in columns, only the three fronts
import sys,re,collections,statistics as st
sys.path.insert(0,'work/b14')
import f20b
from f20 import pages
import numpy as np
SER=lambda q:sum(1 for a,b in zip(q,q[1:]) if 0<b-a<=3)/max(1,len(q)-1)
def raw(f):
    PG=[f20b.join(f20b.lines(ws)) for ws in pages(f)];return PG
def row(p,r,s,e,v,t,ex,fix):return dict(p=p,y=r['y'],h=v[:s],v=v[s:e],t=t,e=ex,fix=fix,lab=' '.join(w[4] for w in r['o']),x0=r['n'][0][0])
def gap(PG,want):# the total is a little more than the candidates: the difference is NOTA
    R=[(p,r) for p,L in enumerate(PG) for r in L if len(r['n'])>=want+2];C=collections.Counter()
    for _,r in R:
        v=[a[2] for a in r['n']];n=len(v)
        for s in(0,1,2,3):
            e=s+want;a=sum(v[s:e])
            for t in range(e,min(n,e+12)):
                if a>0 and 0<=v[t]-a<=.1*v[t]+6 and not any(v[e:t]):C[(n,s,t)]+=1;break
    if not C:return None
    (n,s,t),c=C.most_common(1)[0]
    if c<.6*len(R):return None
    out=[]
    for p,r in R:
        v=[a[2] for a in r['n']]
        for (n2,s2,t2),c2 in C.most_common(4):
            if len(v)==n2:
                a=sum(v[s2:s2+want])
                if 0<=v[t2]-a<=.1*v[t2]+6 and (a or v[t2]==0):
                    o=row(p,r,s2,s2+want,v,v[t2],[],3);o['v']=o['v']+[v[t2]-a];out.append(o);break
    return dict(rows=out,k=want+1,n=len(R),bad=[],SH=['gap',(n,s,t)],pages=len(PG))
def parts(PG,want,nota=True):# a wide table printed as two or three narrower ones, each with its own total or a common one at the end
    P=[]
    for p,L in enumerate(PG):
        Lr=[r for r in L if len(r['n'])>=4 and not all(b[2]-a[2]==1 for a,b in zip(r['n'][2:],r['n'][3:]))]
        if len(Lr)<3:continue
        n=collections.Counter(len(r['n']) for r in Lr).most_common(1)[0][0];G=[r for r in Lr if len(r['n'])==n];q=[r['n'][0][2] for r in G]
        if SER(q)<.6 and len(q)>3:
            q=[r['n'][1][2] for r in G]
            if SER(q)<.6:continue
            c=1
        else:c=0
        P.append((p,n,c,G))
    if not P:return None
    # tables: a new one begins when the serial numbers start again
    T=[];last=None
    for p,n,c,G in P:
        a=G[0]['n'][c][2]
        if last is None or a<last-2 or n!=T[-1]['n']:T.append(dict(n=n,c=c,R=[]))
        T[-1]['R']+=[(p,r) for r in G];last=G[-1]['n'][c][2]
    if len(T)<2:return None
    # same booths in neighbouring tables are put side by side
    grp=[]
    for t in T:
        d={r['n'][t['c']][2]:(p,r) for p,r in t['R']}
        if grp and len(set(grp[-1][0][0])&set(d))>.7*min(len(d),len(grp[-1][0][0])) and len(grp[-1])<4:grp[-1].append((d,t))
        else:grp.append([(d,t)])
    out=[]
    for g in grp:
        if len(g)<2:continue
        for b in g[0][0]:
            if not all(b in d for d,_ in g):continue
            v=[];tt=None;p,r=g[0][0][b]
            for d,t in g:v+=[a[2] for a in d[b][1]['n']][t['c']+1:];v.append('|')
            out.append((b,p,r,v))
    if not out:return None
    # which cells are totals: find, for the whole set, cuts so that candidates add up
    W=collections.Counter(tuple(i for i,x in enumerate(v) if x=='|') for *_,v in out);cut=W.most_common(1)[0][0];S=[v for *_,v in out if tuple(i for i,x in enumerate(v) if x=='|')==cut]
    def cells(drop):return [i for i in range(cut[-1]+1) if i not in cut and i not in drop]
    best=None
    seg=[];a=0
    for c in cut:seg.append((a,c));a=c+1
    # each part may end with up to three cells that are no candidates
    import itertools
    for tail in itertools.product([(h,q) for h in(0,1) for q in range(0,5)],repeat=len(seg)):
        if tail[0][0]:continue
        idx=[i for (a,b),(h,q) in zip(seg,tail) for i in range(a+h,b-q)]
        if len(idx)!=want and not(nota and len(idx)==want+1):continue
        ok=0
        for v in S:
            x=sum(v[i] for i in idx);rest=[v[i] for (a,b),(h,q) in zip(seg,tail) for i in range(b-q,b)]
            if x and (x in rest or not rest):ok+=1
        if best is None or ok>best[0]:best=(ok,idx,tail)
    if not best or best[0]<.5*len(S):return None
    rows=[]
    for b,p,r,v in out:
        if len(v)<=max(best[1]):continue
        if tuple(i for i,x in enumerate(v) if x=='|')!=cut:continue
        w=[v[i] for i in best[1]];rest=[v[i] for (a,c),(h,q) in zip(seg,best[2]) for i in range(c-q,c)]
        if rest and sum(w) not in rest:continue
        rows.append(dict(p=p,y=r['y'],h=[b],v=w,t=sum(w),e=[],fix=4,lab=' '.join(q[4] for q in r['o']),x0=0))
    return dict(rows=rows,k=len(best[1]),n=len(out),bad=[],SH=['parts',best[2]],pages=len(PG))
def rounds(PG,want):# booths in columns, candidates in lines; a table may run on over the page
    A=[(p,r) for p,L in enumerate(PG) for r in L if len(r['n'])>=2];seen={};rows=[];H=None;V=[];nc=0
    def close(tot):
        nonlocal V,H
        if H and len(V)>=want:
            b,X=H
            for j in range(len(b)):
                c=[w[j] for w in V[:want]]
                if None in c:continue
                if tot is not None:
                    t=tot[j]
                    if t is not None and t!=sum(w[j] or 0 for w in V):continue
                if b[j] not in seen:seen[b[j]]=1;rows.append(dict(p=0,y=float(b[j]),h=[b[j]],v=c,t=sum(c),e=[],fix=5,lab='',x0=0))
        V=[]
    def lay(r,sk):
        w=[None]*len(H[0]);g=(H[1][-1]-H[1][0])/max(1,len(H[1])-1)
        for a,b,x in r['n'][sk:]:
            j=min(range(len(w)),key=lambda j:abs((a+b)/2-H[1][j]))
            if abs((a+b)/2-H[1][j])<.55*g and w[j] is None:w[j]=x
        return w
    for p,r in A:
        v=[a[2] for a in r['n']];hit=None
        for s in(0,1):
            w=v[s:];m=1
            while m<len(w) and w[m]==w[m-1]+1:m+=1
            if m>=5 and m>=len(w)-4:hit=(s,m);break
        if hit and not(V and v[0]==len(V)+1 and sum(v[hit[0]:])<30):
            if len(V)>=want:close(None)
            V=[];q=r['n'][hit[0]:hit[0]+hit[1]];H=([a[2] for a in q],[(a[0]+a[1])/2 for a in q]);continue
        if not H:continue
        if v[0]==len(V)+1 and len(v)>=.6*len(H[0]) and len(V)<want+1:V.append(lay(r,1));continue
        if len(V)>=want and re.search('total',' '.join(w[4] for w in r['o']),re.I) and len(v)>=.6*len(H[0]):close(lay(r,0));H=None
    if H and len(V)>=want:close(None)
    if len(rows)<8:return None
    rows.sort(key=lambda r:r['y']);return dict(rows=rows,k=want,n=len(rows),bad=[],SH=['rounds'],pages=len(PG))
def fronts(f):# Kerala 2009, eight seats: booth, name, LDF, UDF, BJP
    import subprocess
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    if not re.search(r'LDF\s+UDF\s+BJP',t):return None
    rows=[]
    for l in t.split('\n'):
        m=re.match(r'\s*(\d+\s?[A-Z]?)\s+(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s*$',l)
        if m and not re.search('total',m.group(2),re.I):v=[int(m.group(i)) for i in(3,4,5)];rows.append(dict(p=0,y=len(rows),h=[int(re.sub(r'\D','',m.group(1)))],v=v,t=sum(v),e=[],fix=6,lab=m.group(2),x0=0))
    return dict(rows=rows,k=3,n=len(rows),bad=[],SH=['fronts'],pages=1)
def twice(PG,want):# a sheet without totals that begins with two numbers: the line and the polling station
    R=[(p,r) for p,L in enumerate(PG) for r in L if len(r['n'])==want+2];o=[]
    if len(R)<20 or SER([r['n'][0][2] for _,r in R])<.7:return None
    for p,r in R:
        v=[a[2] for a in r['n']]
        if v[:4]!=[1,2,3,4]:o.append(dict(p=p,y=r['y'],h=[v[1]],v=v[2:],t=sum(v[2:]),e=[],fix=2,lab=' '.join(w[4] for w in r['o']),x0=r['n'][0][0]))
    return o
def read(f,want,nota=True):# the layout that gives the official number of columns for the most booths
    d=f20b.sheet(f,want,nota)
    if d.get('why')=='no text':return None
    def ok(d):
        k=d['k']
        if k==want or nota and k==want+1:return True
        if k<want and k>=5 and d['rows'] and len(d['rows'])>.6*d['n']:return 'short'
        if k>want and d['rows']:
            V=np.array([r['v'] for r in d['rows']]);return (V.sum(0)>0).sum()<=want+1
        return False
    c=[]
    if d.get('rows') and want and ok(d):c.append((len(d['rows'])*(.3 if ok(d)=='short' else 1),d))
    if want and (not c or c[0][0]<.6*d['n']):
        PG=d.get('P') or raw(f)
        x=fronts(f)
        if x:c.append((len(x['rows'])*5,x))
        for g in((gap,parts,rounds) if nota else (parts,rounds)):
            try:x=g(PG,want,nota) if g is parts else g(PG,want)
            except Exception as e:x=None
            if x and x['rows']:c.append((len(x['rows'])*(.97 if g is gap else 1),x))
        o,k=f20b.plain(PG)
        if k==want or nota and k==want+1:c.append((len(o)*.6,dict(rows=o,k=k,n=len(o),bad=[],SH=['plain'],pages=len(PG))))
        o=twice(PG,want)
        if o:c.append((len(o)*.6,dict(rows=o,k=want,n=len(o),bad=[],SH=['plain'],pages=len(PG))))
    if not c:return d if d.get('rows') else None
    x=max(c,key=lambda x:x[0])[1];x.pop('P',None);x.setdefault('pages',len(d.get('P',[])));return x
