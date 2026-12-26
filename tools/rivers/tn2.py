# tunnels in India from the mapped roads and railways: pieces joined into whole tunnels
import pickle,shapely,numpy as np,collections,sys,time,json
from shapely.ops import substring
from pkarc import unpack
T0=time.time();t=json.load(open('./site/data/local.json'));A=unpack(t['arcs']) if isinstance(t['arcs'],str) else t['arcs'];tr=t['transform'];sx,sy=tr['scale'];ox,oy=tr['translate'];AR=[]
for a in A:
    c=np.cumsum(np.array(a,float),0);AR.append(c*[sx,sy]+[ox,oy])
def ring(r):
    o=[]
    for i in r:
        q=AR[i] if i>=0 else AR[~i][::-1];o.append(q if not o else q[1:])
    return np.concatenate(o)
D=[]
for k,O in t['objects'].items():
    for g in O['geometries']:
        if not g.get('arcs'):continue
        P=[g['arcs']] if g['type']=='Polygon' else g['arcs'];D.append((g.get('properties',{}).get('i') or g.get('id'),shapely.make_valid(shapely.MultiPolygon([(ring(p[0]),[ring(h) for h in p[1:]]) for p in P if len(ring(p[0]))>3]))))
print(len(D),D[0][0],round(time.time()-T0));ID=[i for i,_ in D];TR=shapely.STRtree([g for _,g in D]);pickle.dump(D,open('rv/dg.pkl','wb'))
S=pickle.load(open('rv/tseg.pkl','rb'));o=[]
def km(g):
    c=np.asarray(g.coords);f=np.cos(np.radians(c[:,1].mean()));return float(np.hypot(np.diff(c[:,0])*f,np.diff(c[:,1])).sum()*111.32)
for s,c,n,r,tb,w,wkb in S:
    g=shapely.from_wkb(wkb);m=g.interpolate(.5,normalized=True);j=TR.query(m,predicate='intersects')
    if not len(j):continue
    for b in tb:
        a,z=b if b else (0,1);q=substring(g,a,z,normalized=True) if b else g
        if q.geom_type!='LineString' or q.length==0:continue
        o.append(dict(s=s,c=c,n=n,r=r,w=w,g=q,km=km(q),d=ID[j[0]]))
print('pieces in India',len(o),collections.Counter((x['s'],x['c']) for x in o),round(time.time()-T0));pickle.dump(o,open('rv/tpc.pkl','wb'))
P=list(range(len(o)))
def f(i):
    while P[i]!=i:P[i]=P[P[i]];i=P[i]
    return i
pts=[];own=[]
for i,x in enumerate(o):
    for e in (x['g'].coords[0],x['g'].coords[-1]):pts.append(e);own.append(i)
pts=np.array(pts);t=shapely.STRtree(shapely.points(pts));a,b=t.query(shapely.buffer(shapely.points(pts),.00025),predicate='intersects')
for i,j in zip(a,b):
    u,v=own[i],own[j]
    if u!=v and o[u]['s']==o[v]['s']:P[f(u)]=f(v)
C=collections.defaultdict(list)
for i in range(len(o)):C[f(i)].append(o[i])
T=[dict(s=L[0]['s'],c=collections.Counter(x['c'] for x in L).most_common(1)[0][0],km=sum(x['km'] for x in L),mx=max(x['km'] for x in L),k=len(L),n=[a for a,_ in collections.Counter(x['n'] for x in L if x['n']).most_common(3)],r=sorted({q[0] or q[1] for x in L for q in x['r'] if q[0] or q[1]}),w=sorted({v for x in L for v in x['w']}),d=collections.Counter(x['d'] for x in L).most_common(1)[0][0],g=shapely.MultiLineString([x['g'] for x in L])) for L in C.values()]
pickle.dump(T,open('rv/tj.pkl','wb'));print('tunnels',len(T),collections.Counter(x['s'] for x in T))
for s in('road','rail'):
    A=[x for x in T if x['s']==s];print(s,{k:sum(x['mx']>=k for x in A) for k in(.1,.2,.3,.5,1,2,3,5)})
for x in sorted(T,key=lambda x:-x['mx'])[:60]:print(round(x['mx'],2),round(x['km'],2),x['k'],x['s'],x['c'],x['n'],x['r'][:3],x['d'],[v for v in x['w'] if v!='is_tunnel'])
