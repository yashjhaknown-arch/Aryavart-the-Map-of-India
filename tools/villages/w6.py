# national district layer + village packs + manifest
import sys,json,os,subprocess,shapely,pandas as pd,pickle,time,re
from shapely.geometry import mapping,shape
from multiprocessing import Pool
B,O=sys.argv[1:3];T=time.time()
def u(a): s,g=a;g=shapely.make_valid(shapely.simplify(g,.0003));return s,shapely.union_all(shapely.buffer(g,.0012,quad_segs=2,join_style='mitre')).buffer(-.0012,quad_segs=2,join_style='mitre')
if __name__=='__main__':
  X=pickle.load(open(B+'/out/didx2.pkl','rb'))
  if not os.path.exists(B+'/out/dun.pkl'):
    M=pd.read_pickle(B+'/out/w1.pkl');J=[(s,M.g.loc[i].values) for s,i in pickle.load(open(B+'/out/tag.pkl','rb'))];import collections;U=collections.defaultdict(list)
    for f in json.load(open(B+'/out/vall.geojson'))['features']: U[f['properties']['d']].append(shape(f['geometry']))
    J+=[(s,g) for s,g in U.items()];J.sort(key=lambda j:-len(j[1]))
    with Pool(4) as p: R=p.map(u,J,chunksize=2)
    pickle.dump(R,open(B+'/out/dun.pkl','wb'));print('union',len(R),time.time()-T,flush=True)
  R=pickle.load(open(B+'/out/dun.pkl','rb'))
  import numpy as np,collections
  t=json.load(open(O+'/data/seats.json'));tr=t['transform'];A=[np.cumsum(np.array(a),0)*tr['scale']+tr['translate'] for a in t['arcs']];ring=lambda r:np.vstack([A[i] if i>=0 else A[~i][::-1] for i in r]);SP={}
  for g in t['objects']['st']['geometries']:
    P=[shapely.Polygon(ring(p[0]),[ring(h) for h in p[1:]]) for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])];SP[g['properties']['zz']]=shapely.make_valid(shapely.union_all([shapely.make_valid(p) for p in P]))
  G=collections.defaultdict(list);[G[s[:2]].append((s,shapely.make_valid(g))) for s,g in R];allu=shapely.union_all([shapely.simplify(g,.002) for _,g in R]);R=[]
  for st,L in G.items():
    gap=SP[st].difference(shapely.union_all([g for _,g in L])).difference(allu) if st in SP else None
    if gap is None or gap.area<1e-4 or len(L)<2 and gap.area<1e-4: R+=L;continue
    pts=[];own=[]
    for i,(s,g) in enumerate(L):
      q=np.unique(np.round(shapely.get_coordinates(shapely.segmentize(shapely.simplify(g,.01),.05)),3),axis=0);pts.append(q);own+=[i]*len(q)
    pts=np.vstack(pts);_,u=np.unique(pts,axis=0,return_index=True);pts=pts[u];own=np.array(own)[u]
    if len(L)==1: R.append((L[0][0],L[0][1].union(gap)));continue
    V=shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(pts),extend_to=SP[st].envelope));tree=shapely.STRtree(V);a,b=tree.query(shapely.points(pts),predicate='intersects');cells=collections.defaultdict(list)
    for p,v in zip(a,b): cells[own[p]].append(v)
    for i,(s,g) in enumerate(L): R.append((s,shapely.make_valid(g.union(shapely.union_all(V[sorted(set(cells[i]))]).intersection(gap)))))
  print('gaps filled',time.time()-T,flush=True);R=[(s,shapely.union_all([p for p in shapely.get_parts(g) if p.geom_type=='Polygon'])) for s,g in R]
  json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(d=s),geometry=mapping(g)) for s,g in R]),open(B+'/out/dun.geojson','w'))
  r=subprocess.run([B+'/node/node_modules/.bin/mapshaper','-i',B+'/out/dun.geojson','name=d','snap','snap-interval=0.0015','-clean','gap-fill-area=30km2','sliver-control=0','-simplify','weighted','keep-shapes','14%','-o',B+'/out/local2.json','format=topojson','quantization=60000'],capture_output=True,text=True);print(r.stderr[-300:],time.time()-T)
  t=json.load(open(B+'/out/local2.json'));tgt=6e5;P={};cur=b'';n=0;os.makedirs(O+'/v',exist_ok=True)
  for f in os.listdir(O+'/v'):
    if re.fullmatch(r'\d+\.(json|bin)',f): os.remove(f'{O}/v/{f}')
  for s in sorted(X):
    z=open(f'{B}/out/w/{s}.gz','rb').read()
    if cur and len(cur)+len(z)>tgt: open(f'{O}/v/{n}.bin','wb').write(cur);n+=1;cur=b''
    P[s]=[n,len(cur),len(z)];cur+=z
  open(f'{O}/v/{n}.bin','wb').write(cur)
  for g in t['objects']['d']['geometries']: s=g['properties']['d'];q={k:v for k,v in X[s].items() if k!='z'};g['properties']=dict(i='d-'+s,f=P[s],**q)
  j=json.dumps(t,separators=(',',':'));assert j.isascii();open(O+'/data/local.json','w').write(j);print('districts',len(t['objects']['d']['geometries']),'of',len(X),'local.json MB',len(j)/1e6,'packs',n+1,time.time()-T)
