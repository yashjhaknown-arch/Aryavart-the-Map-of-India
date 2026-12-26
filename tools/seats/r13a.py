# place -> assembly seat shares: villages by their centre point, towns by overlap of their outline -> out/pt.pkl
import json,gzip,pickle,sys,os,numpy as np,pandas as pd,shapely,time
from shapely.geometry import shape,Polygon,MultiPolygon
from multiprocessing import Pool
B,O=sys.argv[1:3];K=pickle.load(open(B+'/out/key.pkl','rb'))
def polys(t,geoms):
  s=np.array(t['transform']['scale']);o=np.array(t['transform']['translate']);A={}
  def arc(i):
    j=~i if i<0 else i
    if j not in A: A[j]=np.cumsum(np.array(t['arcs'][j]),0)*s+o
    return A[j][::-1] if i<0 else A[j]
  ring=lambda r:np.vstack([arc(i)[(1 if q else 0):] for q,i in enumerate(r)])
  out=[]
  for g in geoms:
    P=[] if not g.get('type') else [g['arcs']] if g['type']=='Polygon' else g['arcs'];Q=[]
    for p in P:
      R=[ring(r) for r in p]
      if len(R[0])>=4: Q.append(Polygon(R[0],[r for r in R[1:] if len(r)>=4]))
    out.append(shapely.make_valid(MultiPolygon(Q)) if Q else None)
  return out
def seats():
  t=json.load(open(O+'/data/seats.json'));g=t['objects']['ac']['geometries'];return [x['properties'] for x in g],polys(t,g)
def one(s):
  t=json.loads(gzip.open(f'{B}/out/w/{s}.gz').read());V=max(t['objects'].values(),key=lambda o:len(o.get('geometries',[])))['geometries'];tv=K[s][0]
  assert len(V)==len(tv),(s,len(V),len(tv));ix=[i for i,q in enumerate(tv) if q and q>='800000' or V[i]['properties'].get('t')]
  P=polys(t,[V[i] for i in ix]);st=s[:2];T=TR.get(st);r=[]
  if not T: return r
  tr,ids,G=T
  for i,p in zip(ix,P):
    if p is None or not tv[i]: continue
    h=[(ids[j],p.intersection(G[j]).area) for j in tr.query(p)];z=sum(a for _,a in h)
    if z: r.append((tv[i],[(j,a/z) for j,a in h if a/z>.1 or a>.02*AR[j]]))
    else: j=tr.nearest(p.centroid);r.append((tv[i],[(ids[j],1)]))
  return r
if __name__=='__main__':
  T0=time.time();PR,G=seats();TR={};AR={p["i"]:(g.area if g is not None else 1) for p,g in zip(PR,G)}
  for st in {p['i'][:2] for p in PR}:
    q=[j for j,p in enumerate(PR) if p['i'][:2]==st and G[j] is not None];TR[st]=(shapely.STRtree([G[j] for j in q]),[PR[j]['i'] for j in q],[G[j] for j in q])
  with Pool(4) as pl: R=[x for r in pl.imap_unordered(one,[k for k in K if k[:2] in ('ap', 'ar', 'br', 'cg', 'hr', 'jh', 'ka', 'mh', 'ml', 'mn', 'mp', 'pb', 'rj', 'tn', 'tr', 'uk', 'up', 'wb')],chunksize=1) for x in r]
  S={};
  for q,l in R: S.setdefault(q,[]).extend(l)
  M=pd.read_pickle(B+'/out/w1.pkl')[['tv','x','y','st']].drop_duplicates('tv');M=M[~M.tv.isin(S)&M.st.isin(['ap', 'ar', 'br', 'cg', 'hr', 'jh', 'ka', 'mh', 'ml', 'mn', 'mp', 'pb', 'rj', 'tn', 'tr', 'uk', 'up', 'wb'])];n=0
  for st,g in M.groupby('st'):
    if st not in TR: print('no seats',st,len(g));continue
    tr,ids,_=TR[st];P=shapely.points(g.x.values,g.y.values);a,b=tr.query(P,predicate='within');d=dict(zip(a,b));m=[i for i in range(len(P)) if i not in d]
    if m: n+=len(m);d.update(zip(m,tr.nearest(P[m])))
    for i,q in enumerate(g.tv.values): S[q]=[(ids[d[i]],1)]
  pickle.dump(S,open(B+'/out12/pt_m.pkl','wb'));print(len(S),'nearest used',n,'split towns',sum(len(v)>1 for v in S.values()),round(time.time()-T0))
