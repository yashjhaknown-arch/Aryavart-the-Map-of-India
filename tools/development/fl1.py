# long unbroken routes for the moving pictures: highways, railways, metro, rivers
import json,math,sys
S='./site/data/';L=json.load(open(S+'devl.json'));D=list(json.load(open(S+'dev.json'))['d']);ST=sorted({k[2:4] for k in D})
def dec(e,p):
    o=[];x=y=0;i=0
    while i<len(e):
        r=[]
        for _ in 0,1:
            s=v=0
            while True:
                c=ord(e[i])-63;i+=1;v|=(c&31)<<s;s+=5
                if c<32:break
            r.append(~(v>>1) if v&1 else v>>1)
        x+=r[0];y+=r[1];o.append((x/p,y/p))
    return o
def enc(P,p=1e3):
    o=[];a=b=0
    for x,y in P:
        X,Y=round(x*p),round(y*p)
        for d in(X-a,Y-b):
            v=~(d<<1) if d<0 else d<<1
            while v>=32:o.append(chr((32|v&31)+63));v>>=5
            o.append(chr(v+63))
        a,b=X,Y
    return''.join(o)
def dp(P,t):
    n=len(P);k=[0]*n;k[0]=k[-1]=1;st=[(0,n-1)]
    while st:
        i,j=st.pop();ax,ay=P[i];dx,dy=P[j][0]-ax,P[j][1]-ay;l=dx*dx+dy*dy;b=t*t;m=0
        for q in range(i+1,j):
            ex,ey=P[q][0]-ax,P[q][1]-ay;u=max(0,min(1,(ex*dx+ey*dy)/l)) if l else 0;ex-=u*dx;ey-=u*dy;e=ex*ex+ey*ey
            if e>b:b=e;m=q
        if m:k[m]=1;st+=[(i,m),(m,j)]
    return[p for p,z in zip(P,k) if z]
ln=lambda P:sum(math.dist(a,b) for a,b in zip(P,P[1:]))
def chains(pcs,q):
    N={};c0=lambda p:(math.floor(p[0]*q),math.floor(p[1]*q))
    for i,(s,P) in enumerate(pcs):
        for e in 0,1:N.setdefault(c0(P[-e]),[]).append((i,e,P[-e]))
    def near(p):
        x,y=c0(p);return[(j,e) for a in(-1,0,1) for b in(-1,0,1) for j,e,z in N.get((x+a,y+b),[]) if math.dist(p,z)<1/q]
    used=set();out=[];O=sorted(range(len(pcs)),key=lambda i:-ln(pcs[i][1]))
    def hd(P,back):
        A=P[::-1] if back else P;a=A[-1];b=A[-2]
        for p in A[-2::-1]:
            b=p
            if math.dist(a,b)>.03:break
        l=math.dist(a,b) or 1;return((a[0]-b[0])/l,(a[1]-b[1])/l)
    for i in O:
        if i in used:continue
        used.add(i);C=[pcs[i]]
        for back in 0,1:
            while 1:
                s,P=C[0] if back else C[-1];p=P[0] if back else P[-1];h=hd(P,back);best=None
                for j,e in near(p):
                    if j in used:continue
                    Q=pcs[j][1] if e==0 else pcs[j][1][::-1];g=hd(Q[:40][::-1],0);c=-(g[0]*h[0]+g[1]*h[1])
                    if c>.5 and(not best or c>best[0]):best=(c,j,Q)
                if not best:break
                _,j,Q=best;used.add(j);it=(pcs[j][0],Q[::-1] if back else Q);C.insert(0,it) if back else C.append(it)
        out.append(C)
    return out
def pack(k,prec,tol,mn,byname,q=60):
    G={}
    for r in L[k]:
        for a,e in zip(r[1::2],r[2::2]):
            P=dec(e,prec)
            if len(P)>1:G.setdefault(r[0] if byname else 0,[]).append((ST.index(D[a][2:4]),P))
    A=[]
    for g in G.values():A+=chains(g,q)
    A=[c for c in A if sum(ln(P) for _,P in c)>=mn];A.sort(key=lambda c:-sum(ln(P) for _,P in c));o=[];n=0
    for c in A:
        m=[]
        for s,P in c:
            if m and m[-1][0]==s:m[-1][1]+=P if math.dist(P[0],m[-1][1][-1])>1e-9 else P[1:]
            else:m.append([s,list(P)])
        r=[]
        for s,P in m:
            P=dp(P,tol)
            if len(P)>1:r+=[s,enc(P)];n+=len(P)
        if r:o.append(r)
    print(k,'pieces',sum(map(len,G.values())),'routes',len(o),'points',n,'longest km',[round(111*sum(ln(P) for _,P in c)) for c in A[:4]]);return o
F=dict(st=ST,nh=pack('nh',1e3,.009,.12,True),xp=pack('xp',1e4,.009,.1,True),rl=pack('rl',1e3,.009,.3,False,45),mt=pack('mt',1e4,.002,.02,True,300))
from shapely.geometry import shape,Point,LineString,MultiLineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
t=json.load(open(S+'local.json'));tr=t.get('transform');arcs=[]
for a in t['arcs']:
    x=y=0;o=[]
    for p in a:
        if tr:x+=p[0];y+=p[1];o.append((x*tr['scale'][0]+tr['translate'][0],y*tr['scale'][1]+tr['translate'][1]))
        else:o.append((p[0],p[1]))
    arcs.append(o)
def ring(r):
    o=[]
    for a in r:
        A=arcs[a] if a>=0 else arcs[~a][::-1];o+=A if not o else A[1:]
    return o
from shapely.geometry import Polygon
W={}
for g in next(iter(t['objects'].values()))['geometries']:
    R=[g['arcs']] if g['type']=='Polygon' else g['arcs']
    for r in R:
        q=Polygon(ring(r[0]))
        W.setdefault(g['properties']['i'][2:4],[]).append(q if q.is_valid else q.buffer(0))
W={k:unary_union(v).buffer(.004) for k,v in W.items()};I=unary_union(list(W.values()))
R=[];names={}
for f in json.load(open('dl/ne/rivers.json'))['features']:
    if f['geometry'] is None or(f['properties'].get('scalerank') or 9)>8:continue
    g=shape(f['geometry'])
    if not g.intersects(I):continue
    for l in(g.geoms if hasattr(g,'geoms') else[g]):
        c=l.intersection(I)
        for z in(c.geoms if hasattr(c,'geoms') else[c]):
            if z.geom_type=='LineString' and z.length>.15:
                P=dp([p[:2] for p in z.coords],.012);m=z.interpolate(.5,normalized=True);s=min(W,key=lambda k:W[k].distance(m));R.append((z.length,[ST.index(s),enc(P)]));names[f['properties'].get('name')]=names.get(f['properties'].get('name'),0)+z.length
R.sort(key=lambda r:-r[0]);F['rv']=[r for _,r in R];print('rivers',len(R),sorted(names.items(),key=lambda x:-x[1])[:14])
json.dump(F,open('out/flow/flow.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print(os.path.getsize('out/flow/flow.json'))
