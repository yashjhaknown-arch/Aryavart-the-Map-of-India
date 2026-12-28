#!/usr/bin/env python3
"""The small squares of the homepage map → data/cube.bin
cube.py BASE.json V0.json,V1.json,… TURBINES.pkl DISTRICTS.json
BASE   squares inside India with their seat and district (base.js)
V…     people (census 2011) and night light (VIIRS 2023) summed over villages and towns (grid.js)
TURBINES  wind turbines and metro stations of the open street map (Overture, December 2026; turbines.py)"""
import json,sys,pickle,math,gzip,struct,collections
import numpy as np
GE24=('INC',13.7) # Nagaon, Assam, in 2024: 7,88,850 to 5,76,619 of 15,49,998 votes
b=json.load(open(sys.argv[1]));V=[json.load(open(f)) for f in sys.argv[2].split(',')];W,M=pickle.load(open(sys.argv[3],'rb'))
s,NX,NY=b['s'],b['NX'],b['NY'];R=math.pi/180;x0,x1=68,97.6;sc=1000/((x1-x0)*R);my=lambda y:math.log(math.tan(math.pi/4+y*R/2));y0=my(37.3)
proj=lambda x,y:((x-x0)*R*sc,(y0-my(y))*sc);cell=lambda x,y:int(y//s)*NX+int(x//s)
full={c[1]*NX+c[0] for c in b['C'] if c[2]>=8};near=lambda c:any((c[1]+j)*NX+c[0]+i in full for i in(-1,0,1) for j in(-1,0,1))
C=[c for c in b['C'] if c[2]>=8 or not near(c)];C.sort(key=lambda c:(c[1],c[0]));K=[c[1]*NX+c[0] for c in C];ix={k:i for i,k in enumerate(K)};N=len(C)
def snap(x,y):
    k=cell(x,y)
    if k in ix:return ix[k]
    a=[(abs(i)+abs(j),ix[k+j*NX+i]) for i in(-1,0,1) for j in(-1,0,1) if k+j*NX+i in ix];return min(a)[1] if a else None
P=np.zeros(N);lost=0;A=np.zeros(N);L=np.zeros(N)
for v in V:
    for k,n in v['P'].items():
        i=snap((int(k)%NX+.5)*s,(int(k)//NX+.5)*s)
        if i is None:lost+=n
        else:P[i]+=n
    for k,n in v['A'].items():
        i=ix.get(int(k))
        if i is not None:A[i]+=n;L[i]+=v['L1'][k]
L=np.where(A>0,L/np.maximum(A,1e-9),0);print(N,'squares; people',round(P.sum()),'not placed',round(lost),'light 50/90/99 %',np.percentile(L,[50,90,99,100]).round(1))
t=json.load(open('data/seats.json'))['objects'];pc=[g['properties'] for g in t['pc']['geometries']];pi={p['i']:i for i,p in enumerate(pc)}
lo=list(json.load(open('data/local.json'))['objects'].values())[0]['geometries'];di={g['properties']['i']:i for i,g in enumerate(lo)}
from shapely import from_geojson,contains_xy,prepare
ind=json.load(open('data/india.json'));T=ind['transform'];arcs=[]
for a in ind['arcs']:
    x=y=0;o=[]
    for dx,dy in a:x+=dx;y+=dy;o.append((x*T['scale'][0]+T['translate'][0],y*T['scale'][1]+T['translate'][1]))
    arcs.append(o)
g=list(ind['objects'].values())[0]['geometries'][0];ring=lambda r:sum(((arcs[i] if i>=0 else arcs[~i][::-1])[(n>0):] for n,i in enumerate(r)),[])
from shapely.geometry import MultiPolygon,Polygon
I=MultiPolygon([Polygon(ring(q[0])) for q in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])]).buffer(.02);prepare(I)
w=np.zeros(N);n=0
for x,y,_ in W:
    if not contains_xy(I,x,y):continue
    i=snap(*proj(x,y));n+=1
    if i is not None:w[i]+=1
from shapely import STRtree,points
# exact borders of the districts, as the page draws them (map units; dist.js writes them out)
dp=[Polygon()]*len(lo)
for name,rings in json.load(open(sys.argv[4])):
    q=Polygon()
    for r in sorted((Polygon(r).buffer(0) for r in rings if len(r)>3),key=lambda r:-r.area):q=q.symmetric_difference(r)
    dp[di[name]]=q
wq=STRtree(dp).query(points([proj(x,y) for x,y,_ in W]),predicate='intersects');wd=collections.Counter(wq[1].tolist()).most_common(14);print('turbines by district',[(lo[i]['properties']['n'],n) for i,n in wd])
print('turbines on the open map',len(W),'in India',n,'placed',int(w.sum()),'most in one square',int(w.max()))
def dec(S,q):
    i=x=y=0;o=[]
    while i<len(S):
        v=[]
        for _ in 'ab':
            r=h=0
            while 1:
                c=ord(S[i])-63;i+=1;r|=(c&31)<<h;h+=5
                if c<32:break
            v.append(~(r>>1) if r&1 else r>>1)
        x+=v[0];y+=v[1];o.append((x/q,y/q))
    return o
def km(lines,q):
    a=np.zeros(N)
    for l in lines:
        for S in l:
            p=dec(S,q)
            for (ax,ay),(bx,by) in zip(p,p[1:]):
                d=math.hypot((bx-ax)*math.cos((ay+by)/2*R),by-ay)*111.2;m=max(1,int(d/2))
                for j in range(m):
                    f=(j+.5)/m;i=snap(*proj(ax+(bx-ax)*f,ay+(by-ay)*f))
                    if i is not None:a[i]+=d/m
    return a
f=json.load(open('data/devl.json'));st=lambda r:r[2::2]
nh=km([st(r) for r in f['nh']],1e3);xp=km([st(r) for r in f['xp']],1e4);rl=km([st(r) for r in f['rl']],1e3);mt=km([st(r) for r in f['mt']],1e4)
print('km: highways',round(nh.sum()),'expressways',round(xp.sum()),'rail',round(rl.sum()),'metro',round(mt.sum()))
rj=json.load(open('data/rivers.json'));rv=np.zeros(N,int)
for t0 in(3,2,1):
    a=km([r[8::2] for r in rj['r'] if r[1]==t0],1e3);rv[a>1]=4-t0
print('river squares',collections.Counter(rv.tolist()))
def un(S):
    a=[];i=0
    while i<len(S):
        r=h=0
        while 1:
            c=ord(S[i])-63;i+=1;r|=(c&31)<<h;h+=5
            if c<32:break
        a.append(~(r>>1) if r&1 else r>>1)
    return a
m=rj['m'];x,c=un(m['x']),un(m['c']);px=py=0;D=[];Y=un(m['y']);H=un(m['h'])
for j,nm in enumerate(m['n'].split('\n')):
    px+=x[2*j];py+=x[2*j+1];i=snap(*proj(px/1e3,py/1e3))
    if i is not None and c[j]>0 and m['s'][j]=='0':D.append((c[j]/100,nm,i))
D.sort(reverse=True);print('dams with storage',len(D),D[:5])
now=json.load(open('data/now.json'))['tw'];tap=[round(100*now['v'][g['properties']['i']][1]/now['v'][g['properties']['i']][0]) if now['v'].get(g['properties']['i'],[0])[0] else -1 for g in lo]
print('tap water known for',sum(v>=0 for v in tap),'of',len(tap),'districts',now['d'])
for p in pc:
    if p['i']=='as-ls-9' and p['y']==2026:p['w'],p['m']=GE24
assert all(p['y']==2024 or p['i']=='as-ls-9' for p in pc),'another by-election: enter the result of 2024'
PT=sorted({p['w'] for p in pc});h={'s':s,'x':NX,'y':NY,'n':N,'ds':[[g['properties']['n'],g['properties']['i'][2:4],a] for g,a in zip(lo,tap)],'ls':[[p['n'],p['i'],PT.index(p['w']),p['m']] for p in pc],'pt':PT,'dam':[[i,round(a),n] for a,n,i in D[:160]],'twd':now['d'],'wd':wd,'wt':int(w.sum())}
u16=lambda a:np.clip(np.round(a),0,65535).astype('<u2').tobytes();u32=lambda a:np.round(a).astype('<u4').tobytes()
J=json.dumps(h,ensure_ascii=False,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
o=struct.pack('<I',len(J))+J+u32(P)+u16(np.array(K))+u16(np.array([di.get(c[5],65535) for c in C]))+u16(np.array([pi.get(c[4],65535) for c in C]))+u16(L)+u16(w)+u16(nh)+u16(xp)+u16(rl)+u16(mt)+u16(rv)
open('data/cube.bin','wb').write(gzip.compress(o,9,mtime=0));print('data/cube.bin',len(gzip.compress(o,9)),'bytes; no seat',sum(c[4] is None for c in C),'no district',sum(c[5] is None for c in C))
