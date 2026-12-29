"""The homepage's data in high resolution: data/cube.bin (squares of about 23 km, for phones), data/cubef.bin (about 12 km) and data/lines.bin (rivers, roads, rails)
cube.py TURBINES.pkl DISTRICTS.json ELEVATION_FOLDER BASE_COARSE V,V,V,V BASE_FINE V,V,V,V
BASE  squares inside India with their seat and district (base.js, base4.js);  V  people (census 2011) and night light (VIIRS 2023) by square (grid.js, grid4.js)
ELEVATION_FOLDER  Terrain Tiles, zoom 7 (elevation.py)"""
import json,sys,pickle,math,gzip,struct,collections,os
import numpy as np
from PIL import Image
from shapely import from_geojson,contains_xy,prepare,STRtree,points
from shapely.geometry import MultiPolygon,Polygon,LineString
GE24=('INC',13.7) # Nagaon, Assam, in 2024: 7,88,850 to 5,76,619 of 15,49,998 votes
TU,DI,EL=sys.argv[1:4];W,M=pickle.load(open(TU,'rb'));R=math.pi/180;x0,x1=68,97.6;sc=1000/((x1-x0)*R);my=lambda y:math.log(math.tan(math.pi/4+y*R/2));y0=my(37.3)
proj=lambda x,y:((x-x0)*R*sc,(y0-my(y))*sc)
# ---- heights
Z=7;n=2**Z;T={tuple(map(int,f[:-4].split('_'))):f for f in os.listdir(EL)};X0=min(k[0] for k in T);X1=max(k[0] for k in T);Y0=min(k[1] for k in T);Y1=max(k[1] for k in T);G=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
for (x,y),f in T.items():
    a=np.asarray(Image.open(EL+'/'+f).convert('RGB')).astype(np.float32);G[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
def holes(G):# lakes without a height in the tiles are not sea: they take the height of the nearest ground
    from scipy.ndimage import label,distance_transform_edt as dt
    lb,k=label(G<=0);w=np.bincount(lb.ravel());w[0]=0;sea=lb==w.argmax();h=(G<=0)&~sea&(dt(~sea)>25);i=dt(h,return_distances=False,return_indices=True);return np.where(h,G[tuple(i)],G)
G=holes(G)
gx=lambda X:((X/(R*sc)+x0+180)/360*n-X0)*256                      # map units → pixel of the mosaic
gy=lambda Y:((1-(y0-Y/sc)/math.pi)/2*n-Y0)*256
def high(X,Y,h):# mean height of a square with half side h
    a,b=int(gx(X-h)),int(math.ceil(gx(X+h)));c,d=int(gy(Y-h)),int(math.ceil(gy(Y+h)));return float(np.maximum(0,G[max(0,c):d,max(0,a):b]).mean())
def low(X,Y,r=1):
    a,b=int(gx(X)),int(gy(Y));return float(np.maximum(0,G[max(0,b-r):b+r+1,max(0,a-r):a+r+1]).min())
# ---- light and shade of the hills, one pixel about 3 km: grey 128 is level ground
def relief(out,w=1000,h=1090,q=62):
    a,b,c,d=gx(0),gx(1000),gy(0),gy(1090);m=np.maximum(0,G[int(c)-8:int(d)+9,int(a)-8:int(b)+9]);k=1222*math.cos(math.radians(23))
    from scipy.ndimage import gaussian_filter as gf
    L=0
    for sg,wt,ex in((1.1,.5,5.5),(4,.5,11)):
        z=gf(m,sg);dy,dx=np.gradient(z,k);dy=-dy;n=np.sqrt(1+(ex*dx)**2+(ex*dy)**2)
        for az,v in((315,.62),(275,.22),(5,.16)):
            t=math.radians(az);L=L+wt*v*(-(ex*dx)*math.sin(t)*math.cos(.72)-(ex*dy)*math.cos(t)*math.cos(.72)+math.sin(.72))/n
    L=(L-math.sin(.72));L=np.clip(128+L*205,8,250).astype(np.uint8);im=Image.fromarray(L).resize((w,h),Image.LANCZOS,box=(a-int(a)+8,c-int(c)+8,a-int(a)+8+b-a,c-int(c)+8+d-c));im.save(out,quality=q,method=6);print(out,im.size,os.path.getsize(out),'bytes; mean',np.asarray(im).mean().round(1))
relief('data/relief.webp')
print('Everest side of Sikkim',round(high(*proj(88.15,27.70),1)),'Delhi',round(high(*proj(77.2,28.6),2)),'Ooty',round(high(*proj(76.7,11.4),1)))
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
def un(S):
    a=[];i=0
    while i<len(S):
        r=h=0
        while 1:
            c=ord(S[i])-63;i+=1;r|=(c&31)<<h;h+=5
            if c<32:break
        a.append(~(r>>1) if r&1 else r>>1)
    return a
t=json.load(open('data/seats.json'))['objects'];pc=[g['properties'] for g in t['pc']['geometries']];pi={p['i']:i for i,p in enumerate(pc)}
lo=list(json.load(open('data/local.json'))['objects'].values())[0]['geometries'];di={g['properties']['i']:i for i,g in enumerate(lo)}
ind=json.load(open('data/india.json'));TR=ind['transform'];arcs=[]
for a in ind['arcs']:
    x=y=0;o=[]
    for dx,dy in a:x+=dx;y+=dy;o.append((x*TR['scale'][0]+TR['translate'][0],y*TR['scale'][1]+TR['translate'][1]))
    arcs.append(o)
g=list(ind['objects'].values())[0]['geometries'][0];ring=lambda r:sum(((arcs[i] if i>=0 else arcs[~i][::-1])[(k>0):] for k,i in enumerate(r)),[])
I=MultiPolygon([Polygon(ring(q[0])) for q in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])]).buffer(.02);prepare(I)
dp=[Polygon()]*len(lo)
for name,rings in json.load(open(DI)):
    q=Polygon()
    for r in sorted((Polygon(r).buffer(0) for r in rings if len(r)>3),key=lambda r:-r.area):q=q.symmetric_difference(r)
    dp[di[name]]=q
wq=STRtree(dp).query(points([proj(x,y) for x,y,_ in W]),predicate='intersects');wd=collections.Counter(wq[1].tolist()).most_common(14)
f=json.load(open('data/devl.json'));st=lambda r:r[2::2];rj=json.load(open('data/rivers.json'))
now=json.load(open('data/now.json'))['tw'];tap,tap0=[[round(100*now['v'][g['properties']['i']][k]/now['v'][g['properties']['i']][0]) if now['v'].get(g['properties']['i'],[0])[0] else -1 for g in lo] for k in(1,2)]
for p in pc:
    if p['i']=='as-ls-9' and p['y']==2026:p['w'],p['m']=GE24
assert all(p['y']==2024 or p['i']=='as-ls-9' for p in pc),'another by-election: enter the result of 2024'
PT=sorted({p['w'] for p in pc});u16=lambda a:np.clip(np.round(a),0,65535).astype('<u2').tobytes()
def cubes(base,vs,out,least):
    b=json.load(open(base));V=[json.load(open(f)) for f in vs.split(',')];s,NX,NY=b['s'],b['NX'],b['NY'];cell=lambda x,y:int(y//s)*NX+int(x//s)
    full={c[1]*NX+c[0] for c in b['C'] if c[2]>=least};near=lambda c:any((c[1]+j)*NX+c[0]+i in full for i in(-1,0,1) for j in(-1,0,1))
    C=[c for c in b['C'] if c[2]>=least or not near(c)];C.sort(key=lambda c:(c[1],c[0]));K=[c[1]*NX+c[0] for c in C];ix={k:i for i,k in enumerate(K)};N=len(C)
    def snap(x,y,r=1):
        k=cell(x,y)
        if k in ix:return ix[k]
        a=[(i*i+j*j,ix[k+j*NX+i]) for i in range(-r,r+1) for j in range(-r,r+1) if k+j*NX+i in ix];return min(a)[1] if a else None
    r=max(1,round(7.5/s));P=np.zeros(N);lost=0;A=np.zeros(N);L=np.zeros(N)
    for v in V:
        for k,n_ in v['P'].items():
            i=snap((int(k)%NX+.5)*s,(int(k)//NX+.5)*s,r)
            if i is None:lost+=n_
            else:P[i]+=n_
        for k,n_ in v['A'].items():
            i=ix.get(int(k))
            if i is not None:A[i]+=n_;L[i]+=v['L1'][k]
    L=np.where(A>0,L/np.maximum(A,1e-9),0);w=np.zeros(N)
    # a square without a village of its own takes the light of its neighbours
    e=np.array([high((k%NX+.5)*s,(k//NX+.5)*s,s/2) for k in K])
    for x,y,_ in W:
        if contains_xy(I,x,y):
            i=snap(*proj(x,y),r)
            if i is not None:w[i]+=1
    def km(lines,q):
        a=np.zeros(N)
        for l in lines:
            for S in l:
                p=dec(S,q)
                for (ax,ay),(bx,by) in zip(p,p[1:]):
                    d=math.hypot((bx-ax)*math.cos((ay+by)/2*R),by-ay)*111.2;m=max(1,int(d/2))
                    for j in range(m):
                        u=(j+.5)/m;i=snap(*proj(ax+(bx-ax)*u,ay+(by-ay)*u),r)
                        if i is not None:a[i]+=d/m
        return a
    nh=km([st(r) for r in f['nh']],1e3);xp=km([st(r) for r in f['xp']],1e4);rl=km([st(r) for r in f['rl']],1e3);mt=km([st(r) for r in f['mt']],1e4);rv=np.zeros(N,int)
    for t0 in(3,2,1):rv[km([q[8::2] for q in rj['r'] if q[1]==t0],1e3)>1]=4-t0
    m=rj['m'];x,c=un(m['x']),un(m['c']);px=py=0;D=[]
    for j,nm in enumerate(m['n'].split('\n')):
        px+=x[2*j];py+=x[2*j+1];q=proj(px/1e3,py/1e3);i=snap(*q,r)
        if i is not None and c[j]>0 and m['s'][j]=='0':D.append((c[j]/100,nm,i,q))
    D.sort(reverse=True)
    rn=[]
    for nm,at in(('Ganga',.74),('Yamuna',.45),('Brahmaputra',.62),('Godavari',.55),('Krishna',.35),('Narmada',.18),('Cauvery',.6),('Mahanadi',.55),('Indus',.5),('Chambal',.5)):
        r_=next((q for q in rj['r'] if q[0]==nm),None)
        if not r_:print('no river',nm);continue
        p=[proj(*c) for S in r_[8::2] for c in dec(S,1e3)];l=LineString(p);q=l.interpolate(at,normalized=True);i=snap(q.x,q.y,r+1)
        if i is not None:rn.append([i,nm])
    h={'s':s,'x':NX,'y':NY,'n':N,'ds':[[g['properties']['n'],g['properties']['i'][2:4],a,b] for g,a,b in zip(lo,tap,tap0)],'ls':[[p['n'],p['i'],PT.index(p['w']),p['m']] for p in pc],'pt':PT,'dam':[[i,round(a),n_,round(q[0],1),round(q[1],1)] for a,n_,i,q in D[:240]],'riv':rn,'twd':now['d'],'wd':wd,'wt':int(w.sum())}
    J=json.dumps(h,ensure_ascii=False,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
    o=struct.pack('<I',len(J))+J+np.round(P).astype('<u4').tobytes()+b''.join(u16(a) for a in(np.diff(np.array(K),prepend=0),np.array([di.get(c[5],65535) for c in C]),np.array([pi.get(c[4],65535) for c in C]),L,w,nh,xp,rl,mt,rv,e))
    z=gzip.compress(o,9,mtime=0);open(out,'wb').write(z)
    print(out,N,'squares of',s,'people',round(P.sum()),'not placed',round(lost),'turbines',int(w.sum()),'km',[round(a.sum()) for a in(nh,xp,rl,mt)],'highest',round(e.max()),'bytes',len(z),'no seat',sum(c[4] is None for c in C),'no light',int((L==0).sum()))
cubes(sys.argv[4],sys.argv[5],'data/cube.bin',8);cubes(sys.argv[6],sys.argv[7],'data/cubef.bin',4)
# ---- lines: kind, width class, points in tenths of a map unit; rivers from the source to the sea, with the height of the valley
O=[];cnt=collections.Counter()
def add(kind,p,tol,elev=False):
    if len(p)<2:return
    q=list(LineString(p).simplify(tol).coords);z=[low(*c) for c in q] if elev else [0]*len(q)
    if elev:
        for i in range(1,len(z)):z[i]=min(z[i],z[i-1])# a river does not climb
    if LineString(q).length<(.8 if kind<6 else 1.2):return
    O.append((kind,q,z));cnt[kind]+=len(q)
def joined(L,gap):# pieces that follow one another become one line
    o=[]
    for p in L:
        if o and math.hypot(o[-1][-1][0]-p[0][0],o[-1][-1][1]-p[0][1])<gap:o[-1]+=p[1:]
        else:o.append(list(p))
    return o
for r in sorted((ring(q[0]) for q in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])),key=len,reverse=True):
    p=Polygon([proj(*c) for c in r]) if len(r)>4 else Polygon()
    if p.area>.6:
        p=p.buffer(0).buffer(1.1).buffer(-1.1)
        for q in getattr(p,'geoms',[p]):
            if q.area<=.5:continue
            run=[] # the creeks of the Sundarbans would only make a blot
            for c in list(q.exterior.coords)+[None]:
                if c and not(674<c[0]<707 and 582<c[1]<618):run.append(c)
                else:
                    if len(run)>1:add(0,run,.32)
                    run=[]
sys.path.insert(0,'tools/seats');import pkarc
tp=pkarc.load('data/seats.json');tq=tp['transform'];use=collections.defaultdict(set)
for k_,q in enumerate(tp['objects']['st']['geometries']):
    for ri in (q['arcs'] if q['type']=='MultiPolygon' else [q['arcs']]):
        for rr in ri:
            for a_ in rr:use[a_ if a_>=0 else ~a_].add(k_)
L5=[]
for a_,w_ in use.items():
    if len(w_)>1:
        z_=np.cumsum(np.array(tp['arcs'][a_],float),0)*tq['scale']+tq['translate'];L5.append([proj(*c) for c in z_])
for p in L5:add(5,p,.3)
for r in rj['r']:
    p=[[proj(*c) for c in dec(S,1e3)] for S in r[8::2]]
    for q in joined([q for q in p if len(q)>1],3):add(1 if r[1]==1 and r[3] and r[3]>=700 else 2 if r[1]==1 else 3,q,.35)
P=lambda L,q:[[proj(*c) for c in dec(S,q)] for S in L]
for r in f['nh']:
    for q in joined(P(st(r),1e3),.4):add(6,q,.9)
for r in f['xp']:
    for q in joined(P(st(r),1e4),.6):add(7,q,.6)
for q in joined(P(st(f['rl'][0]),1e3),.4):add(8,q,.9)
for r in f['mt']:
    for q in joined(P(st(r),1e4),.4):add(9,q,.05)
H=[];X=[]
for k,q,z in O:
    a=np.round(np.array(q)*20).astype(int);H+=[k,len(a)];d=np.vstack([a[:1],np.diff(a,axis=0)]);X.append(d)
X=np.concatenate(X);assert np.abs(X).max()<32768
o=struct.pack('<II',len(H)//2,len(X))+np.array(H,'<u2').tobytes()+X[:,0].astype('<i2').tobytes()+X[:,1].astype('<i2').tobytes();z=gzip.compress(o,9,mtime=0);open('data/lines.bin','wb').write(z);print('data/lines.bin',len(O),'lines',dict(cnt),'bytes',len(z))
