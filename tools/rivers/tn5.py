# all real tunnels of the open map: pieces with their own names -> whole tunnels -> hill above -> twin tubes paired -> matched with the known ones
import pickle,shapely,numpy as np,collections,os,re,time,json,urllib.request
from concurrent.futures import ThreadPoolExecutor
from shapely.ops import linemerge,substring
from PIL import Image
T0=time.time();D=pickle.load(open('rv/dg.pkl','rb'));ID=[i for i,_ in D];TR=shapely.STRtree([g for _,g in D]);S=pickle.load(open('rv/tnm.pkl','rb'));o=[]
def km(g):
    c=np.asarray(g.coords);f=np.cos(np.radians(c[:,1].mean()));return float(np.hypot(np.diff(c[:,0])*f,np.diff(c[:,1])).sum()*111.32)
ROAD={'motorway','trunk','primary','secondary','tertiary','unclassified','residential'}
for q in S:
    if q['subtype']=='road' and q['class'] not in ROAD:continue
    g=shapely.from_wkb(q['geometry']);F=(q['road_flags'] or [])+(q['rail_flags'] or []);nm=q['names'] or {};rl=[r for r in nm.get('rules') or [] if r['variant']=='common' and not r['language']] or ([{'value':nm['primary'],'between':None}] if nm.get('primary') else [])
    al=[r for r in nm.get('rules') or [] if r['variant']!='common' and r['value']]
    for x in F:
        if 'is_tunnel' not in (x['values'] or []):continue
        a,z=x['between'] or (0,1);w={v for y in F for v in y['values'] or [] if (y['between'] or (0,1))[0]<(a+z)/2<(y['between'] or (0,1))[1]}
        p=substring(g,a,z,normalized=True) if x['between'] else g
        if p.geom_type!='LineString' or p.length==0:continue
        m=p.interpolate(.5,normalized=True);j=TR.query(m,predicate='intersects')
        if not len(j):continue
        def cv(r):b=r['between'] or (0,1);return max(0,min(z,b[1])-max(a,b[0]))/(z-a)
        N=sorted([(cv(r),r['value']) for r in rl+al if cv(r)>.6],key=lambda t:-t[0]);rt=[(r.get('ref'),r.get('name')) for r in q['routes'] or [] if cv(r)>.6]
        o.append(dict(s=q['subtype'],c=q['class'],n=[v for _,v in N],r=rt,w=w,g=p,km=km(p),d=ID[j[0]]))
print('pieces',len(o),round(time.time()-T0))
P=list(range(len(o)))
def f(i):
    while P[i]!=i:P[i]=P[P[i]];i=P[i]
    return i
pts=[];own=[]
for i,x in enumerate(o):
    for e in (x['g'].coords[0],x['g'].coords[-1]):pts.append(e);own.append(i)
pts=np.array(pts);t=shapely.STRtree(shapely.points(pts));a,b=t.query(shapely.buffer(shapely.points(pts),.0002),predicate='intersects')
for i,j in zip(a,b):
    u,v=own[i],own[j]
    if u!=v and o[u]['s']==o[v]['s']:P[f(u)]=f(v)
C=collections.defaultdict(list)
for i in range(len(o)):C[f(i)].append(o[i])
def path(L):
    g=linemerge(shapely.MultiLineString([x['g'] for x in L])) if len(L)>1 else L[0]['g']
    return g if g.geom_type=='LineString' else max(g.geoms,key=lambda q:q.length)
MT=re.compile(r'metro|underpass|\bline[- ]?\d|(purple|pink|blue|green|orange|yellow|red|aqua|violet|magenta|brown|grey) line|metro corridor|RRTS|namo bharat|monorail|car ?shed|siding',re.I);T=[]
for L in C.values():
    c=collections.Counter(x['c'] for x in L).most_common(1)[0][0];n=[a for a,_ in collections.Counter(v for x in L for v in x['n']).most_common(4)]
    if c in('subway','tram','light_rail','funicular') or any(MT.search(v) for v in n):continue
    g=path(L);k=km(g)
    if k<.15:continue
    T.append(dict(s=L[0]['s'],c=c,n=n,r=sorted({v for x in L for q in x['r'] for v in q if v}),w=set.union(*[set(x['w']) for x in L]),d=collections.Counter(x['d'] for x in L).most_common(1)[0][0],g=g,km=k,k=len(L)))
print('whole tunnels',len(T),collections.Counter(x['s'] for x in T))
Z=12;N=2**Z;H={}
def ij(p):
    X=(p[:,0]+180)/360*N;s=np.radians(p[:,1]);Y=(1-np.log(np.tan(s)+1/np.cos(s))/np.pi)/2*N;x=X*256-.5;y=Y*256-.5;return x,y,np.floor(x).astype(int),np.floor(y).astype(int)
need=set()
for x in T:
    n=max(9,int(x['km']/.03)+1);x['p']=np.array([x['g'].interpolate(i/(n-1),normalized=True).coords[0] for i in range(n)]);_,_,i,j=ij(x['p'])
    for a in(0,1):
        for b in(0,1):need|=set(zip(((i+a)//256).tolist(),((j+b)//256).tolist()))
def get(t):
    f=f'rv/dem/{t[0]}_{t[1]}.png'
    if not os.path.exists(f):
        for k in range(4):
            try:b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{t[0]}/{t[1]}.png',timeout=20).read();open(f,'wb').write(b);break
            except Exception as e:
                if k==3:raise
                time.sleep(1+k)
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32);return t,a[...,0]*256+a[...,1]+a[...,2]/256-32768
with ThreadPoolExecutor(16) as p:H=dict(p.map(get,sorted(need)))
def ht(p):
    x,y,i,j=ij(p);u=x-i;v=y-j
    def q(a,b):return np.array([H[(m//256,n//256)][n%256,m%256] for m,n in zip(a,b)])
    return q(i,j)*(1-u)*(1-v)+q(i+1,j)*u*(1-v)+q(i,j+1)*(1-u)*v+q(i+1,j+1)*u*v
for x in T:
    h=ht(x['p']);t=np.linspace(0,1,len(h));c=h-(h[0]*(1-t)+h[-1]*t);x['h']=h;x['cov']=float(c.max());x['sh']=float((c>8).mean())
print('heights',len(H),round(time.time()-T0))
# twin tubes: same kind, near each other all along, similar length
m=np.array([x['p'][len(x['p'])//2] for x in T]);used=set();U=[]
def hd(a,b):
    f=np.cos(np.radians(a[:,1].mean()));d=np.hypot((a[:,None,0]-b[None,:,0])*f,a[:,None,1]-b[None,:,1])*111.32;return float(max(d.min(1).max(),d.min(0).max()))
for i in sorted(range(len(T)),key=lambda i:-T[i]['km']):
    if i in used:continue
    x=T[i];g=[x];used.add(i)
    for j in np.where(np.hypot(m[:,0]-m[i,0],m[:,1]-m[i,1])<.02)[0]:
        if j in used or T[j]['s']!=x['s'] or T[j]['km']<x['km']*.6:continue
        if hd(x['p'][::3],T[j]['p'][::3])<max(.12,.12*x['km']):g.append(T[j]);used.add(j)
    x=dict(x);x['tubes']=len(g);x['n']=list(dict.fromkeys(v for y in g for v in y['n']));x['r']=sorted({v for y in g for v in y['r']});x['w']=set.union(*[y['w'] for y in g]) if len(g)==1 else {v for v in set.union(*[y['w'] for y in g]) if sum(v in y['w'] for y in g)>len(g)/2};x['cov']=max(y['cov'] for y in g);U.append(x)
pickle.dump(U,open('rv/tu.pkl','wb'));print('after pairing',len(U),collections.Counter((x['s'],x['tubes']) for x in U))
for s in('road','rail'):
    A=[x for x in U if x['s']==s];print(s,{(k,c):sum(x['km']>=k and x['cov']>=c for x in A) for k in(.2,.3,.5,1,2) for c in(10,15,20)})
print(collections.Counter(v for x in U if x['km']>=.3 and x['cov']>=15 for v in x['w']).most_common(9));print(round(time.time()-T0))
