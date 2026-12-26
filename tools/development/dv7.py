# power plants, mines, airports and ports as points with district -> out/dv/pts.pkl
import pyarrow.parquet as pq,collections,shapely,numpy as np,re,pickle
from topo import feats
D=list(feats('./site/data/local.json'));ID=[p['i'] for p,_ in D];G=np.array([g for _,g in D],object);tr=shapely.STRtree(G)
def at(g):
    c=shapely.point_on_surface(g);r=tr.query(c,predicate='intersects')
    if len(r):return ID[r[0]]
    n=tr.query_nearest(c,max_distance=.12);return ID[n[0]] if len(n) else None
def area(g):
    y=g.centroid.y;return shapely.transform(g,lambda c:np.c_[c[:,0]*np.cos(np.radians(y)),c[:,1]]*111.32).area
def mw(s):
    m=re.match(r'^\s*([\d.,]+)\s*(gw|mw|kw|w)',(s or '').lower());
    if not m:return 0
    try:v=float(m[1].replace(',','') if not re.match(r'^\d+,\d{1,2}$',m[1]) else m[1].replace(',','.'))
    except:return 0
    return v*{'gw':1000,'mw':1,'kw':.001,'w':1e-6}[m[2]]
def rows(f):
    T=pq.read_table(f);nm=T.column('names' if 'names' in T.column_names else 'names.primary').to_pylist();nm=[x['primary'] if isinstance(x,dict) else x for x in nm]
    return zip(T['subtype'].to_pylist(),T['class'].to_pylist(),nm,[dict(x or []) for x in T['source_tags'].to_pylist()],shapely.from_wkb(T['geometry'].to_pylist()))
P=[];W=[];A=[]
for s,c,n,t,g in rows('out/dv/inf.parquet'):
    if c=='plant':P.append(dict(n=n or '',src=t.get('plant:source') or '',mw=mw(t.get('plant:output:electricity')),op=t.get('operator') or '',a=area(g) if g.area else 0,d=at(g),xy=tuple(round(v,4) for v in shapely.point_on_surface(g).coords[0]),yr=t.get('start_date') or '',tags=t))
    elif c=='generator' and t.get('generator:source')=='wind':W.append((at(g),mw(t.get('generator:output:electricity'))))
    elif s=='airport' and c in('airport','international_airport','military_airport','private_airport','regional_airport','municipal_airport'):A.append(dict(n=n or '',c=c,iata=t.get('iata') or '',d=at(g),xy=tuple(round(v,4) for v in shapely.point_on_surface(g).coords[0]),st=t.get('operational_status') or t.get('disused') or ''))
Q=[];I=[]
for s,c,n,t,g in rows('out/dv/lu.parquet'):
    if g.area==0:continue
    if c=='quarry' or t.get('industrial')=='mine':Q.append(dict(n=n or '',r=t.get('resource') or t.get('mineral') or '',op=t.get('operator') or '',a=area(g),d=at(g),xy=tuple(round(v,4) for v in shapely.point_on_surface(g).coords[0]),dis=t.get('disused') or t.get('abandoned') or ''))
    elif c in('industrial','works'):I.append(dict(n=n or '',k=t.get('industrial') or t.get('product') or '',op=t.get('operator') or '',a=area(g),d=at(g),xy=tuple(round(v,4) for v in shapely.point_on_surface(g).coords[0])))
pickle.dump(dict(P=P,W=W,A=A,Q=Q,I=I),open('out/dv/pts.pkl','wb'))
S=collections.Counter();C=collections.Counter()
for p in P:S[p['src']]+=p['mw'];C[p['src'],p['mw']>0]+=1
print({k:round(v) for k,v in S.most_common(9)});print(C.most_common(12));print('wind turbines',len(W),round(sum(w[1] for w in W)),sum(w[1]>0 for w in W),'airports',collections.Counter(a['c'] for a in A));print('quarry km2',round(sum(q['a'] for q in Q)),'non-clay',round(sum(q['a'] for q in Q if 'clay' not in q['r'])),'none d',sum(q['d'] is None for q in Q));print('ind km2',round(sum(i['a'] for i in I)),'brick',round(sum(i['a'] for i in I if 'brick' in i['k'])))
