# Tamil Nadu 2009: sheets by counting round, in many layouts. A row: (serial) station (voters) candidates … sum (rejected, total, tendered); the station can sit a little higher than its votes,
# or the candidates stand in lines and the stations in columns. A row counts only if its votes add up to the printed sum.
# → par_tn09.pkl, the form mt.py works with
import sys,glob,os,pickle,re,collections,statistics as st
sys.path.insert(0,'tools/booths')
from multiprocessing import Pool
import f20,off,mt
NU=re.compile(r'^\d{1,6}$');LAB=re.compile(r'^(\d{1,3})\s*[-/]?\s*([A-Z(). /&]*)$')
cl=lambda w:w.replace(',','').strip("'`|:;")
def lines(W):# words → lines; lines that lie less than half a row apart are one
    W=[(w[0],(w[1]+w[3])/2,w[2],cl(w[4])) for w in W if cl(w[4])];W.sort(key=lambda w:(w[1],w[0]));L=[]
    for w in W:
        if L and w[1]-L[-1][0]<=1.6:L[-1][1].append(w)
        else:L.append([w[1],[w]])
    rich=[y for y,l in L if sum(1 for w in l if NU.match(w[3]))>=9];d=[b-a for a,b in zip(rich,rich[1:]) if b-a>4]
    gap=st.median(d) if d else 12;O=[]
    for y,l in L:
        n=sum(1 for w in l if NU.match(w[3]))
        if O and y-O[-1][0]<.46*gap and not(n>=9 and O[-1][2]>=9):O[-1][1]+=l;O[-1][2]+=n;O[-1][0]=y if n>=9 else O[-1][0]
        else:O.append([y,list(l),n])
    # a station's number printed half a row above its votes: to the nearest line of votes
    A=[o for o in O if o[2]>=9]
    if len(A)>4 and sum(1 for o in O if o[2]<9 and len(o[1])<=3 and any(abs(o[0]-a[0])<.58*gap for a in A))>.6*len(A):
        K=[]
        for o in O:
            if o[2]<9 and len(o[1])<=3:
                a=min(A,key=lambda a:abs(a[0]-o[0]))
                if abs(a[0]-o[0])<.58*gap:a[1]+=o[1];continue
            K.append(o)
        O=K
    return [(y,sorted(l)) for y,l,n in O]
def upright(f,want):
    P=[lines(W) for W in f20.pages(f)];C=collections.Counter();H=[]
    for p,L in enumerate(P):
        for y,l in L:
            t=[w[3] for w in l];z=[]
            for i in range(0,max(0,len(t)-want)):
                if i>40:break
                if all(NU.match(x) for x in t[i:i+want+1]):
                    v=[int(x) for x in t[i:i+want]]
                    if sum(v)==int(t[i+want]) and sum(v)>0:z.append(i);C[len(t)-i]+=1
            H.append((p,y,l,t,z))
    if not C:return None
    tail=C.most_common(1)[0][0];B=[];T=[];bad=[]
    for p,y,l,t,z in H:
        n=sum(1 for x in t if NU.match(x))
        if n<want*.8:continue
        i=next((i for i in z if len(t)-i==tail),z[0] if z else None)
        if i is None:
            if n>=want:bad.append((p,y,t))
            continue
        B.append((p,y,t[:i],[int(x) for x in t[i:i+want]],int(t[i+want]),[int(x) for x in t[i+want+1:] if NU.match(x)]))
    # the station's number in the words before the votes
    def lab(h):
        s=' '.join(h);m=re.findall(r'(?<![\d.])(\d{1,3})\s?((?:[A-Z]{1,2})?(?:\s?\([A-Z./ ]+\))?)(?=\s|$)',s.upper());return m
    N=[lab(b[2]) for b in B];withl=sum(1 for q in N if any(x[1] for x in q))
    cnt=collections.Counter(len(re.findall(r'\d+',' '.join(b[2]))) for b in B).most_common(1)[0][0] if B else 0
    O=[]
    named=sum(1 for b in B if sum(1 for x in b[2] if re.search('[A-Za-z]{4}',x))>0)>.5*len(B)
    for (p,y,h,v,t,e),q in zip(B,N):
        if named:# only the first words count: serial, station, letter
            z=[x for x in h if x][:3];m2=re.match(r'^(\d{1,3})([A-Z]{0,2}(?:\([A-Z]+\))?)$',z[1].upper()) if len(z)>1 else None;q=[(m2[1],m2[2] or (re.sub('[^A-Z]','',z[2].upper()) if len(z)>2 and re.match(r'^\(?[AMWGV]{1,2}\)?$',z[2]) else ''))] if m2 else []
        pick=next((x for x in q if x[1]),None)
        if pick is None and q:pick=q[1] if len(q)>1 and cnt>=2 else q[0]
        if pick is None or re.search('TOTAL|VOTES|ROUND|PAGE',' '.join(h).upper()):T.append(dict(p=p,y=y,h=[],v=v,t=t,e=e,fix=0,lab=' '.join(h),x0=0));continue
        au=re.sub('[^A-Z]','',pick[1]);O.append(dict(p=p,y=y,h=[int(pick[0])],v=v,t=t,e=e,fix=0,lab=pick[0]+au,x0=0,ps=int(pick[0]),au=au,hh=' '.join(h)))
    return dict(B=O,T=T,bad=bad,k=want,SH=['rounds',(tail,cnt,want,want)],pages=len(P))
def blanks(f,want):# empty cells stand for 0: every number goes to the column under whose number (1, 2, 3 …) it stands
    P=[lines(W) for W in f20.pages(f)];O=[];T=[];bad=[];X=None
    for p,L in enumerate(P):
        for y,l in L:
            t=[w[3] for w in l]
            if t[:want]==[str(i+1) for i in range(want)] or t[-want:]==[str(i+1) for i in range(want)]:
                q=l[:want] if t[0]=='1' else l[-want:];X=[(w[0]+w[2])/2 for w in q];continue
            if not X:
                z=next((i for i in range(0,max(0,min(6,len(t)-want))) if all(NU.match(x) for x in t[i:i+want+1]) and sum(int(x) for x in t[i:i+want])==int(t[i+want])>0),None)
                if z is None:continue
                X=[(w[0]+w[2])/2 for w in l[z:z+want]]
            g=st.median(b-a for a,b in zip(X,X[1:]));v=[0]*want;h=[];e=[]
            for w in l:
                c=(w[0]+w[2])/2
                if c<X[0]-.62*g or not NU.match(w[3]) and c<X[1]:h.append(w[3])
                elif c>X[-1]+.62*g:e.append(w[3])
                elif NU.match(w[3]):
                    j=min(range(want),key=lambda j:abs(X[j]-c));v[j]=int(w[3]) if not v[j] else v[j]
            e=[int(x) for x in e if NU.match(x)]
            if sum(1 for x in t if NU.match(x))<4 or not e:continue
            if sum(v)!=e[0] or not e[0]:
                if sum(v)>20:bad.append((p,y,t))
                continue
            m=re.findall(r'(?<![\d.])(\d{1,3})\s?((?:[A-Z]{1,2})?(?:\s?\([A-Z./ ]+\))?)(?=\s|$)',' '.join(h).upper());m=next((x for x in m if x[1]),m[-1] if m else None)
            if not m or e[0]>2500 or re.search('TOTAL|VOTES|ROUND|PAGE',' '.join(h).upper()):T.append(dict(p=p,y=y,h=[],v=v,t=e[0],e=e[1:],fix=0,lab=' '.join(h),x0=0));continue
            au=re.sub('[^A-Z]','',m[1]);O.append(dict(p=p,y=y,h=[int(m[0])],v=v,t=e[0],e=e[1:],fix=0,lab=m[0]+au,x0=0,ps=int(m[0]),au=au,hh=' '.join(h)))
    return dict(B=O,T=T,bad=bad,k=want,SH=['rounds',('blank',1,want,want)],pages=len(P)) if O else None
def unglue(l):# "10A(W)11G" is two stations
    o=[]
    for w in l:
        m=re.findall(r'\d{1,3}-?[A-Z]{1,2}(?:\([A-Z]\))?',w[3].upper())
        if len(m)>1 and ''.join(m)==w[3].upper():
            n=len(w[3]);a=0
            for x in m:o.append((w[0]+(w[2]-w[0])*a/n,w[1],w[0]+(w[2]-w[0])*(a+len(x))/n,x));a+=len(x)
        else:o.append(w)
    return o
def side(f,want):# candidates in lines, stations in columns: blocks of lines 1, 2, 3 … (also over two pages); the line above them names the stations. An empty cell is 0
    O=[];bad=[];R=[(p,y,l) for p,W in enumerate(f20.pages(f)) for y,l in lines(W)];i=0;nums=lambda l:[w for w in l if NU.match(w[3])];mid=lambda w:(w[0]+w[2])/2
    while i<len(R):
        t=[w[3] for w in R[i][2]]
        bare=bool(t) and t[0]=='1' and len(nums(R[i][2]))>=6 and not any(re.search('[A-Za-z]',x) for x in t) and any('CANDIDATE NO' in ' '.join(w[3] for w in R[q][2]).upper() for q in range(max(0,i-2),i))
        if not bare and not(t and t[0]=='1' and len(nums(R[i][2]))>=6 and any(re.search('[A-Za-z]{3}',x) for x in t[1:4])):i+=1;continue
        ci=1;rows=[(1,R[i])];j=i+1
        while j<len(R) and ci<want:
            q=[w[3] for w in R[j][2]]
            if q and q[0]==str(ci+1) and len(q)>1 and (bare or re.search('[A-Za-z]',q[1])):ci+=1;rows.append((ci,R[j]))
            elif q and q[0]=='1' and len(nums(R[j][2]))>=6 and len(q)>1 and re.search('[A-Za-z]{3}',q[1]):break
            j+=1
        if ci<want:bad.append((R[i][0],R[i][1],'only',ci));i=j;continue
        full=max(rows,key=lambda r:len(nums(r[1][2][1:])));xs=[mid(w) for w in nums(full[1][2][1:])];n=len(xs);g=st.median(b-a for a,b in zip(xs,xs[1:]));M=[[0]*n for _ in range(want)]
        for c,(p,y,l) in rows:
            for w in nums(l[1:]):
                a=min(range(n),key=lambda a:abs(xs[a]-mid(w)))
                if abs(xs[a]-mid(w))<.6*g:M[c-1][a]=int(w[3])
        hd=[]
        for q in range(i-1,max(-1,i-9),-1):
            z=[(w,re.match(r'^(\d{1,3})[\s-]?([A-Z]{0,2}(?:\([A-Z]+\))?)$',w[3].upper())) for w in unglue(R[q][2])];z=[(w,m) for w,m in z if m]
            if len(z)>=.6*(n-1) and (sum(1 for w,m in z if m[2])>=2 or not hd) and [m[1] for w,m in z]!=[str(k+1) for k in range(len(z))]:hd=z;break
        tot=[]
        for q in range(j,min(len(R),j+6)):
            z=nums(R[q][2])
            if len(z)>=n-1:tot=z;break
        last=sum(1 for c in range(want) if sum(M[c][:n-1])==M[c][n-1])>=want-1
        for a in range(n-1 if last else n):
            v=[M[c][a] for c in range(want)];h=[m for w,m in hd if abs(mid(w)-xs[a])<.55*g];s=sum(v);tt=[int(w[3]) for w in tot if abs(mid(w)-xs[a])<.55*g]
            if not h or not s or not(tt[:1]==[s] or last and all(sum(M[c][:n-1])==M[c][n-1] for c in range(want))):
                if s:bad.append((R[i][0],R[i][1],a,s,tt[:1],bool(h)))
                continue
            au=re.sub('[^A-Z]','',h[0][2]);O.append(dict(p=R[i][0],y=R[i][1],h=[int(h[0][1])],v=v,t=s,e=[],fix=0,lab=h[0][1]+au,x0=0,ps=int(h[0][1]),au=au,hh=''))
        i=j
    return dict(B=O,T=[],bad=bad,k=want,SH=['rounds',('side',1,want,want)],pages=R[-1][0]+1 if R else 0) if O else None
def one(a):
    f,want=a
    try:
        d=upright(f,want)
        if d and len(d['B'])>30:return f,d
        d=blanks(f,want)
        if d and len(d['B'])>30:return f,d
        d=side(f,want)
        if d and len(d['B'])>30:return f,d
        return f,None
    except Exception as e:
        print(f,repr(e)[:200]);return f,None
def num(f):return int(re.sub(r'\D','',f.split('/')[-1]) or 0)
if __name__=='__main__':
    D='work/b14/';F=sorted(glob.glob(D+'f/tn09/*.pdf'),key=num)
    def want(n):
        o=off.GE.get(('Tamil_Nadu',2009,mt.LS.get(f'tn-{n}'),'0'));return sum(1 for c in o if c[1]!='NOTA') if o else 0
    W={num(f):want(num(f)) for f in F}
    with Pool(4) as p:R=p.map(one,[(f,W[num(f)]) for f in F],chunksize=4)
    o={num(f):x for f,x in R}
    for a,x in o.items():# sums of a round or a table that look like a station, and rows a file holds twice
        if not x:continue
        K=[];seen=set()
        for b in x['B']:
            k=(b['lab'],tuple(b['v']))
            if b['t']>2300 or k in seen:continue
            seen.add(k);K.append(b)
        x['B']=K
    pickle.dump(o,open(D+'par_tn09.pkl','wb'),4)
    print('files',len(o),'read',sum(1 for x in o.values() if x),'booths',sum(len(x['B']) for x in o.values() if x),'rows left out',sum(len(x['bad']) for x in o.values() if x))
    print('unread',[(a,W[a]) for a,x in sorted(o.items()) if not x]);print('few',[(a,len(x['B']),len(x['T']),len(x['bad']),x['SH'][1]) for a,x in sorted(o.items()) if x and (len(x['B'])<140 or len(x['bad'])>.03*len(x['B']))])
