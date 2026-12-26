# compare: PIN areas of six cities (polygons) with the seats found from post offices
import json,sys,pickle,collections,numpy as np
from shapely.geometry import shape,Polygon
from shapely import STRtree,make_valid
Z=pickle.load(open('out12/pin.pkl','rb'));keep,none,far,C=pickle.load(open('out12/pin2.pkl','rb'));R=Z['R']
t=json.load(open('re13/data/seats.json'));sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate'];A=[]
for a in t['arcs']:
    a=np.cumsum(np.array(a,float),0);A.append(np.c_[a[:,0]*sx+tx,a[:,1]*sy+ty])
def ring(l):
    o=[]
    for k,i in enumerate(l):
        a=A[i] if i>=0 else A[~i][::-1];o.append(a if not k else a[1:])
    return np.concatenate(o)
def poly(g):
    P=[g['arcs']] if g['type']=='Polygon' else g['arcs'] if g['type']=='MultiPolygon' else [];return make_valid(shape({'type':'MultiPolygon','coordinates':[[ring(r) for r in p] for p in P]}))
G=[poly(g) for g in t['objects']['ac']['geometries']];pr=[g['properties'] for g in t['objects']['ac']['geometries']];pickle.dump((G,pr),open('out12/acgeo.pkl','wb'));T=STRtree(G)
by=collections.defaultdict(list)
for i,r in enumerate(R):
    if keep[i]:by[r[0]].append(i)
tot=same=inn=0
for c in('Ahmedabad','Bangalore','Chennai','Hyderabad','Kolkata','Mumbai'):
    d=json.load(open(f'dl12/pb/{c}/boundary.geojson'));f=d['features'];n=s=w=0
    if c=='Ahmedabad':print(f[0]['properties'])
    miss=[]
    for x in f:
        p=str(x['properties'].get('pincode') or x['properties'].get('PIN') or x['properties'].get('pin_code') or '')[:6];g=make_valid(shape(x['geometry']));a=[(G[i].intersection(g).area/g.area,i) for i in T.query(g)];a=sorted((q for q in a if q[0]>.05),reverse=True)
        if not a or p not in by:continue
        n+=1;k=collections.Counter(int(Z['ac'][i]) for i in by[p]).most_common(1)[0][0];s+=k==a[0][1];w+=any(k==i for _,i in a)
        if not any(k==i for _,i in a):miss.append((p,pr[a[0][1]]['n'],pr[k]['n'] if k>=0 else '-'))
    print(c,len(f),'compared',n,'same first seat',s,'one of its seats',w,miss[:12]);tot+=n;same+=s;inn+=w
print(tot,same,inn)
