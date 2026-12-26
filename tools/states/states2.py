# colours, names, label places -> data/states.json
import json,sys,collections,math,itertools,random
B='./';SITE='./site/'
O=json.load(open(B+'out13.json'));STOP=O['stop'];V=O['V'];n=len(STOP)
same={'MH':'BO','AP':'AN','TS':'HY','KL':'TC','GA':'PT','PY':'FR'}
R=lambda e:same.get(e,e)
adj=collections.defaultdict(set)
for a,l in O['adj'].items():
    for b in l:
        if R(a)!=R(b):adj[R(a)].add(R(b));adj[R(b)].add(R(a))
E=sorted({R(e) for e in O['adj']})
K=7
# colouring by exact search with most-constrained first, spreading the colours evenly by number of seats
W=collections.Counter()
for v in V.values():
    for e in v:W[R(e)]+=1
best=None;random.seed(5)
fix={'RJ':0,'UP':3,'CP':1,'BO':2}
for go in range(4000):
    c=dict(fix);ok=True
    if any(c[a]==c[b] for a in fix for b in fix if a!=b and b in adj[a]):raise SystemExit('fix')
    left=[e for e in E if e not in c]
    while left:
        e=max(left,key=lambda e:(len({c[x] for x in adj[e] if x in c}),len(adj[e]),random.random()));left.remove(e)
        free=[k for k in range(K) if k not in {c[x] for x in adj[e] if x in c}]
        if not free:ok=False;break
        c[e]=random.choice(free)
    if not ok:continue
    load=[0]*K
    for e in c:load[c[e]]+=W[e]
    # second neighbours of the same colour are a small cost
    s2=sum(1 for e in E for x in adj[e] for y in adj[x] if y!=e and y not in adj[e] and c[y]==c[e])
    sc=max(load)/sum(load)*6+s2*.01
    if best is None or sc<best[0]:best=(sc,c,load)
print(best[0],best[2]);c=best[1];col={e:c[R(e)] for e in O['adj']}
print({k:[e for e in col if col[e]==k] for k in range(K)})
NAME={'AS':'Assam','BR':'Bihar','BO':'Bombay','CP':'Madhya Pradesh','MA':[[0,'Madras'],[7,'Tamil Nadu']],'OR':[[0,'Orissa'],[11,'Odisha']],'PU':'Punjab','UP':'Uttar Pradesh','WB':'West Bengal','HY':'Hyderabad','JK':'Jammu and Kashmir','MB':'Madhya Bharat','MY':[[0,'Mysore'],[8,'Karnataka']],'PE':'PEPSU','RJ':'Rajasthan','SA':'Saurashtra','TC':'Travancore-Cochin','AJ':'Ajmer','BH':'Bhopal','BI':'Bilaspur','CO':'Coorg','DL':'Delhi','HP':'Himachal Pradesh','KU':'Kutch','MN':'Manipur','TR':'Tripura','VP':'Vindhya Pradesh','AI':'Andaman and Nicobar Islands','PT':'Portuguese India','FR':'French India','SK':'Sikkim','AN':'Andhra','AP':'Andhra Pradesh','KL':[[0,'Kerala'],[13,'Keralam']],'PY':[[0,'Pondicherry'],[11,'Puducherry']],'LK':[[0,'Laccadive Islands'],[8,'Lakshadweep']],'GJ':'Gujarat','MH':'Maharashtra','GA':[[0,'Goa, Daman and Diu'],[9,'Goa']],'DN':[[0,'Dadra and Nagar Haveli'],[13,'Dadra and Nagar Haveli and Daman and Diu']],'DD':'Daman and Diu','NL':'Nagaland','HR':'Haryana','CH':'Chandigarh','ML':'Meghalaya','MZ':'Mizoram','AR':'Arunachal Pradesh','CG':'Chhattisgarh','UK':[[0,'Uttaranchal'],[11,'Uttarakhand']],'JH':'Jharkhand','TS':'Telangana','LA':'Ladakh'}
# s state, u union territory, x not in India yet
KIND={'AI':'u','LK':'u','PY':'u','CH':'u','DN':'u','DD':'u','LA':'u','PT':'x','FR':'x','SK':[[0,'x'],[8,'s']],'DL':[[0,'s'],[2,'u']],'HP':[[0,'s'],[2,'u'],[7,'s']],'MN':[[0,'s'],[2,'u'],[7,'s']],'TR':[[0,'s'],[2,'u'],[7,'s']],'GA':[[0,'u'],[9,'s']],'MZ':[[0,'u'],[9,'s']],'AR':[[0,'u'],[9,'s']],'JK':[[0,'s'],[12,'u']]}
at=lambda x,i,d='s':d if x is None else x if isinstance(x,str) else [b for a,b in x if a<=i][-1]
for i in range(n):
    e={v[i] for v in V.values()};k=collections.Counter(at(KIND.get(x),i) for x in e);print(STOP[i],dict(k),sorted(x for x in e if at(KIND.get(x),i)=='x'))
# label places: the widest free box for the name inside the state, in map units
from shapely.geometry import shape,box,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import affinity
import numpy as np

# hues for the seven classes: neighbours should differ as much as possible
def lab(h):
    r=[int(h[i:i+2],16)/255 for i in(1,3,5)];r=[((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in r]
    X=(.4124*r[0]+.3576*r[1]+.1805*r[2])/.95047;Y=.2126*r[0]+.7152*r[1]+.0722*r[2];Z=(.0193*r[0]+.1192*r[1]+.9505*r[2])/1.08883
    f=lambda t:t**(1/3) if t>.008856 else 7.787*t+16/116
    return 116*f(Y)-16,500*(f(X)-f(Y)),200*(f(Y)-f(Z))
HUE=[('#d9a441','#c08f35'),('#86ad87','#6c9870'),('#cb7a60','#b8674f'),('#7d9fc4','#6787ad'),('#aa8fc2','#8f77ab'),('#5fa8a0','#4b8f89'),('#d7c877','#a89b52')]
LL=[lab(h[0]) for h in HUE];LD=[lab(h[1]) for h in HUE]
use=collections.defaultdict(set);t=json.load(open(B+'re13/data/seats.json'))
def arcs(a):
    for x in a:
        if isinstance(x,list):yield from arcs(x)
        else:yield x if x>=0 else ~x
for g in t['objects']['ac']['geometries']:
    for a in arcs(g['arcs']):use[a].add(g['properties']['i'])
AW=collections.Counter()
for a,s in use.items():
    if len(s)<2:continue
    x,y=list(s)[:2]
    for k in range(n):
        p,q=col[V[x][k]],col[V[y][k]]
        if V[x][k]!=V[y][k]:AW[tuple(sorted((p,q)))]+=1
bp=min(itertools.permutations(range(K)),key=lambda p:sum(w/math.dist(LL[p[a]],LL[p[b]])**2+.5*w/math.dist(LD[p[a]],LD[p[b]])**2 for (a,b),w in AW.items()))
col={e:bp[c] for e,c in col.items()}
print({HUE[k][0]:[e for e in col if col[e]==k] for k in range(K)})
# places for the names, in map units (same projection as the site)
from shapely.geometry import shape,box
from shapely.ops import unary_union
from shapely import affinity,prepared
import numpy as np
rd=math.pi/180;my=lambda y:math.log(math.tan(math.pi/4+y*rd/2));x0,x1=68,97.6;sc=1000/((x1-x0)*rd);y0=my(37.3);proj=lambda x,y:((x-x0)*rd*sc,(y0-my(y))*sc)
T=t['transform'];AR=[]
for a in t['arcs']:
    x=y=0;o=[]
    for d in a:x+=d[0];y+=d[1];o.append(proj(x*T['scale'][0]+T['translate'][0],y*T['scale'][1]+T['translate'][1]))
    AR.append(o)
def ring(r):
    o=[]
    for a in r:
        q=AR[a] if a>=0 else AR[~a][::-1];o+=q[1:] if o else q
    return o
from shapely.geometry import Polygon
G={}
for g in t['objects']['ac']['geometries']+[g for g in t['objects']['pc']['geometries'] if g['properties']['i'] in V]:
    ps=[g['arcs']] if g['type']=='Polygon' else g['arcs'];G[g['properties']['i']]=unary_union([Polygon(ring(p[0]),[ring(h) for h in p[1:]]).buffer(0) for p in ps])
sets={}
for k in range(n):
    M=collections.defaultdict(list)
    for i,v in V.items():M[v[k]].append(i)
    for e,l in M.items():sets.setdefault((e,tuple(sorted(l))),[]).append(k)
nm=lambda e,k:at(NAME[e],k)
LAB=collections.defaultdict(list)
for (e,l),ks in sorted(sets.items(),key=lambda x:x[1]):
    U=unary_union([G[i] for i in l]).buffer(.05);area=U.area
    big=max(U.geoms,key=lambda g:g.area) if hasattr(U,'geoms') else U
    if e=='AI':big=U
    S=big.simplify(.4);pr=prepared.prep(S);w=max(len(x) for x in nm(e,ks[0]).split())*.52 if ' ' in nm(e,ks[0]) else len(nm(e,ks[0]))*.52;h=1.0*(len(nm(e,ks[0]).split()) if ' ' in nm(e,ks[0]) else 1)
    a,b,c2,d=S.bounds;st=max(c2-a,d-b)/26;best=(0,S.representative_point().x,S.representative_point().y);cx,cy=S.centroid.x,S.centroid.y
    for x in np.arange(a+st/2,c2,st):
        for y in np.arange(b+st/2,d,st):
            if not pr.contains(__import__('shapely').geometry.Point(x,y)):continue
            lo,hi=best[0]*1.0,80
            f=lambda s:pr.contains(box(x-w*s/2,y-h*s/2,x+w*s/2,y+h*s/2))
            if lo and not f(lo*1.02):continue
            for _ in range(7):
                m=(lo+hi)/2
                if f(m):lo=m
                else:hi=m
            z=lo*(1-.12*math.dist((x,y),(cx,cy))/max(c2-a,d-b))
            if z>best[0]:best=(z,x,y)
    for k in ks:LAB[e].append((k,round(best[1]),round(best[2]),round(best[0],1),round(math.sqrt(area))))
# keep only changes
L2={}
for e,l in LAB.items():
    o=[];l.sort()
    for q in l:
        if not o or o[-1][1:]!=q[1:]:o.append(q)
    L2[e]=[list(q) for q in o]
print(len(sets),{e:L2[e] for e in('BO','MA','HY','CP','GJ','DL','SK')})
json.dump({'col':col,'hue':HUE,'NAME':NAME,'KIND':KIND,'L':L2},open(B+'out13b.json','w'))
