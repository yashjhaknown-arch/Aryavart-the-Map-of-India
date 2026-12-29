# word lists of tilted pages, also of tables that lie on their side: skew.py KEY FOLDER n,n → pair_KEY.pkl. Only rows that add up are taken.
import sys,json,pickle,copy,collections,re,os,numpy as np
sys.path.insert(0,'work/b14')
B='work/b14/'
def pages(f):
    J=json.load(open(f));return [[(*w['bbox'],w['text'].strip()) for w in p['words'] if w['text'].strip()] for p in J['pages']]
def groups(v,gap):# sorted values in heaps with a gap between them
    o=np.argsort(v);g=[[o[0]]]
    for a,b in zip(o,o[1:]):
        if v[b]-v[a]>gap:g.append([])
        g[-1].append(b)
    return g
def tilts(x,y,h,n=5):# the likeliest angles, best first
    C=[]
    for s in np.arange(-.045,.0451,.0005):
        v=y-s*x;c=np.histogram(v,bins=np.arange(v.min(),v.max()+h*.35,h*.35))[0];C.append(((c.astype(float)**2).sum(),s))
    C.sort(reverse=True);o=[]
    for q,s in C:
        if all(abs(s-t)>.0012 for t in o):o.append(s)
        if len(o)==n:break
    return o
LAB=re.compile(r'^(?:P\.?S\.?(?:No)?\.?-?)?(\d{1,3}) ?([A-Za-z]?)(?:[-–.(].*)?$')
def table(N,W,h,s,ti,lab=None):# N: x,y,width,value → rows with their columns; lab: x,y,number of the booth
    x=np.array([n[0] for n in N]);y=np.array([n[1] for n in N]);v=y-s*x;L=[g for g in groups(v,h*.42) if len(g)>=max(5,.45*W)]
    if len(L)<2:return []
    I=np.concatenate(L);T=tilts(v[I],x[I],h);t=T[min(ti,len(T)-1)];u=x-t*v;C=[g for g in groups(u[I],h*.45) if len(g)>=max(2,.25*len(L))];m=np.array([np.median(u[I][g]) for g in C]);R=[]
    if not len(m):return []
    for g in L:
        r=[None]*len(m)
        for i in g:
            k=int(np.argmin(abs(m-u[i])))
            if abs(m[k]-u[i])<h*1.4 and r[k] is None:r[k]=N[i][3]
        q=float(np.median(v[g]));z=None
        if lab:
            d=sorted((abs(l[1]-s*l[0]-q),l[2]) for l in lab)
            if d[0][0]<h*.6 and (len(d)<2 or d[1][0]>h*.6 or d[1][1]==d[0][1]):z=d[0][1]
        R.append((q,r,z))
    return R
def solve(R,W):# where the votes stand: a first column, j total
    c=collections.Counter()
    if any(None in r for _,r,_l in R):# stray empty columns: rows that have the usual number of numbers are taken without them
        q=[[x for x in r if x is not None] for _,r,_l in R];w=collections.Counter(map(len,q)).most_common(1)[0][0];cc=collections.Counter()
        for r in q:
            if len(r)!=w:continue
            for a in range(0,5):
                for j in range(a+W,min(a+W+3,len(r))):
                    if r[j]>=10 and sum(r[a:a+W])==r[j]:cc[(a,j,w)]+=1
        if cc:c.update({k:n for k,n in cc.most_common(1)})
    for _,r,_l in R:
        for a in range(0,5):
            for j in range(a+W,min(a+W+3,len(r))):
                if r[j] and sum(x or 0 for x in r[a:a+W])==r[j] and r[j]>=10 and sum(x is None for x in r[a:a+W])<=max(2,.3*W):c[(a,j)]+=1
    return c.most_common(1)[0] if c else (None,0)
SIDE=(lambda x,y:(x,y),lambda x,y:(y,x),lambda x,y:(-y,x),lambda x,y:(-x,-y))
def read(f,W,order=(0,1,2)):
    O=[];st=[];last=None
    for p,ws in enumerate(pages(f)):
        T=[];Lb=[]
        for x0,y0,x1,y1,t in ws:
            c=((x0+x1)/2,(y0+y1)/2);k=LAB.match(t)
            if k and not t.isdigit():Lb.append((*c,int(k[1]),k[2]))
            t=t.replace(',','').replace('O','0').replace('o','0')
            if re.fullmatch(r'\d{1,6}',t):T.append((*c,abs(x1-x0),int(t),abs(y1-y0)))
        if len(T)<2*W:st.append('-');continue
        best=None;done=False
        for side in sorted((0,1,2,3),key=lambda q:q!=last):
            h=float(np.median([min(t[2],t[4]) for t in T])) if side in(1,2) else float(np.median([t[4] for t in T]))
            N=[(*SIDE[side](t[0],t[1]),0,t[3]) for t in T];lb=[(*SIDE[side](l[0],l[1]),l[2]) for l in Lb];X=np.array([n[0] for n in N]);Y=np.array([n[1] for n in N])
            for s in tilts(X,Y,h):
                for ti in range(3):
                    R=table(N,W,h,s,ti,lb);k,n=solve(R,W) if R else (None,0)
                    if best is None or n>best[0]:best=(n,k,side,R)
                    if R and n>=.93*len(R):done=True;break
                if done:break
            if done:break
        n,k,side,R=best;st.append(f'{n}/{len(R)}{"|" if side else ""}')
        if not n:continue
        last=side;a,j=k[:2]
        for y,r,z in R:
            if len(k)>2:
                r=[x for x in r if x is not None]
                if len(r)!=k[2]:continue
            if r[j] and sum(x or 0 for x in r[a:a+W])==r[j]:O.append(dict(p=p,y=y,h=[x for x in r[:a]]+([z] if z else []),z=z,v=[x or 0 for x in r[a:a+W]],t=r[j],e=[x or 0 for x in r[j+1:]]))
    return O,st
def blocks(ws,side):# the tables of a page: usually one, two when a table ends and the next begins on the same page
    T=[];Lb=[]
    for x0,y0,x1,y1,t in ws:
        c=((x0+x1)/2,(y0+y1)/2);k=LAB.match(t)
        if k and not t.isdigit():Lb.append((*SIDE[side](*c),int(k[1])))
        t=t.replace(',','').replace('O','0').replace('o','0')
        if re.fullmatch(r'\d{1,6}',t):T.append((*c,abs(x1-x0),int(t),abs(y1-y0)))
    if len(T)<20:return []
    h=float(np.median([min(t[2],t[4]) for t in T]));N=[(*SIDE[side](t[0],t[1]),0,t[3]) for t in T];best=None
    for s in tilts(np.array([n[0] for n in N]),np.array([n[1] for n in N]),h,3):
        for ti in(0,1):
            R=table(N,6,h,s,ti,Lb)
            if not R:continue
            q=sum(sum(v is not None for v in r) for _,r,_z in R)-.3*sum(sum(v is None for v in r) for _,r,_z in R)
            if best is None or q>best[0]:best=(q,R)
    if not best:return []
    R=[x for x in best[1] if any(v is not None for v in x[1])];F=[(min(i for i,v in enumerate(r) if v is not None),max(i for i,v in enumerate(r) if v is not None)) for _,r,_z in R];c=max(f for f,_ in F)
    if min(l for _,l in F)<c:
        A=[x for x,(f,l) in zip(R,F) if l<c];B=[x for x,(f,l) in zip(R,F) if f>=c-1 and l>=c]
        if len(A)>3 and len(B)>3:return [A,B]
    return [R]
def joined(f,W):# booths whose numbers stand on two pages
    P=pages(f);best=(0,[],None)
    for side in(0,1,2,3):
        K=[(p,b) for p,ws in enumerate(P) for b in blocks(ws,side)];O=[];done=set()
        for i in range(len(K)):
            for j in((i+1,i+2) if i not in done else ()):
                if j>=len(K) or j in done:continue
                for A,B in((K[i],K[j]),(K[j],K[i])):
                    a,b=A[1],B[1];hit=None
                    if abs(len(a)-len(b))>2:continue
                    cl=lambda r:[x for x in r if x is not None];ma=collections.Counter(len(cl(r)) for _,r,_z in a).most_common(1)[0][0];mb=collections.Counter(len(cl(r)) for _,r,_z in b).most_common(1)[0][0]
                    for o in(0,1,-1,2,-2):
                        R=[(y,cl(r)+cl(b[k+o][1]),z or b[k+o][2]) for k,(y,r,z) in enumerate(a) if 0<=k+o<len(b) and len(cl(r))==ma and len(cl(b[k+o][1]))==mb]
                        if len(R)<3:continue
                        for w in(W,):
                            c=collections.Counter()
                            for _,r,_z in R:
                                for s in range(0,5):
                                    for t in range(s+w,min(s+w+3,len(r))):
                                        if r[t]>=10 and sum(r[s:s+w])==r[t]:c[(s,t)]+=1
                            if c and (hit is None or c.most_common(1)[0][1]>hit[0]):k,n=c.most_common(1)[0];hit=(n,k,R)
                    if hit and hit[0]>=max(3,.4*len(hit[2])):
                        n,(s,t),R=hit
                        for y,r,z in R:
                            if r[t]>=10 and sum(r[s:s+W])==r[t]:O.append(dict(p=A[0],y=y,h=r[:s]+([z] if z else []),z=z,v=r[s:s+W],t=r[t],e=r[t+1:]))
                        done|={i,j};break
                if i in done:break
        if len(O)>best[0]:best=(len(O),O,side)
    return best
if __name__=='__main__':
    import off
    K,D=sys.argv[1:3];LS={i:c for i,n,c,*_ in json.load(open(B+'../booth/acpoly.json'))};pf=B+f'pair_{K}.pkl';Q=pickle.load(open(pf,'rb')) if os.path.exists(pf) else {}
    for n in map(int,sys.argv[3].split(',')):
        ls=LS[f'ap-{n-119}']+17 if n>119 else LS[f'ts-{n}'];o=off.GE.get(('Andhra_Pradesh',int('20'+K[2:4]),ls,'0'));W=sum(1 for c in o if c[1]!='NOTA');O,st=read(B+f'f/{D}/{n}.pdf',W);s=[(b['h'][-1] if b['h'] else None) for b in O];s0=[x for x in s if x]
        O=[b for b in O if b['t']<=2600];m=max((len(b['h']) for b in O),default=0);pick=(-1,-1)
        for c in range(m):# the column whose numbers go up by one from row to row
            z=[b['h'][c] if c<len(b['h']) else None for b in O];g=sum(1 for x,y in zip(z,z[1:]) if x and y and y-x in(1,2));pick=max(pick,(g+(.5 if c else 0),c))
        u=set();O2=[]
        for b in O:
            q=b['h'][pick[1]] if 0<=pick[1]<len(b['h']) else None;k=(q,tuple(b['v']))
            if k in u:continue
            u.add(k);b['ps']=q;O2.append(b)
        O=O2;s0=[b['ps'] for b in O if b['ps']]
        print(n,'LS',ls,'candidates',W,'rows',len(O),'votes',sum(b['t'] for b in O),'numbers',(min(s0),max(s0),'twice',len(s0)-len(set(s0)),'none',len(O)-len(s0)) if s0 else None,'pages',' '.join(st)[:130],[(b['ps'],b['t']) for b in O if s0.count(b['ps'])>1][:6])
        if len(O)>40:
            for b in O:b.update(fix=0,lab='',x0=0,h=[b['ps']] if b['ps'] else [])
            Q[n]=dict(B=O,T=[],bad=[],k=W,SH=[(W+6,1,W+1,W+1)],pages=len(st))
    pickle.dump({n:Q[n] for n in map(int,sys.argv[3].split(',')) if n in Q},open(B+f'pn_{K}_{sys.argv[3].split(",")[0]}.pkl','wb'),4)
