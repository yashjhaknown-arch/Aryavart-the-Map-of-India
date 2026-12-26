# outlines of all districts from the corrected files -> out/dun13.pkl -> out/local13.json
import sys,os,time
B='.';ST=sys.argv[1];O='./site'
import json,subprocess,shapely,pandas as pd,pickle,re,gzip,numpy as np,collections
from shapely.geometry import mapping
from multiprocessing import Pool
src=open('../tools/villages/w6b.py').read();exec(src[src.index('def u(a)'):src.index("if __name__=='__main__'")]);T=time.time()
def un(s):
    if s[:2] in('up','br','dl'):
        import rbdeco;g=np.array([x for x in rbdeco.deco(json.loads(gzip.open(f'{B}/out/w13/{s}.gz').read())) if x is not None],object)
    else:g=M.g.loc[NT[s]].values
    return u((s,g))
if __name__=='__main__':
    if ST=='union':
        M=pd.read_pickle(B+'/out/w1.pkl')[['tv','g']];NT=pickle.load(open(B+'/out/tag13.pkl','rb'));K=pickle.load(open(B+'/out/key13.pkl','rb'));S=sorted(K,key=lambda s:-len(K[s][0]))
        with Pool(4) as p:R=p.map(un,S,chunksize=2)
        pickle.dump(R,open(B+'/out/dun13.pkl','wb'));print('union',len(R),round(time.time()-T))
    else:
        R=pickle.load(open(B+'/out/dun13.pkl','rb'));t=json.load(open(B+'/re13/data/seats.json'));tr=t['transform'];A=[np.cumsum(np.array(a),0)*tr['scale']+tr['translate'] for a in t['arcs']];ring=lambda r:np.vstack([A[i] if i>=0 else A[~i][::-1] for i in r]);SP={}
        for g in t['objects']['st']['geometries']:
            P=[shapely.Polygon(ring(p[0]),[ring(h) for h in p[1:]]) for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])];SP[g['properties']['zz']]=shapely.make_valid(shapely.union_all([shapely.make_valid(p) for p in P]))
        G=collections.defaultdict(list);[G[s[:2]].append((s,shapely.simplify(shapely.make_valid(g),.0008))) for s,g in R];sg=[shapely.make_valid(shapely.simplify(shapely.union_all([g for _,g in L]),.002)) for L in G.values()];kk=list(G);J=[(st,L,SP.get(st),[sg[i] for i in range(len(kk)) if kk[i]!=st and SP.get(st) is not None and sg[i].intersects(SP[st])]) for st,L in G.items()];J.sort(key=lambda j:-len(j[1]));print('prep',round(time.time()-T),flush=True)
        with Pool(4) as p:R=[q for r in p.imap_unordered(fillgap,J,chunksize=1) for q in r]
        print('gaps filled',round(time.time()-T),flush=True);R=[(s,shapely.union_all([p for p in shapely.get_parts(g) if p.geom_type=='Polygon'])) for s,g in R]
        json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(d=s,k=.95 if g.area*11300<400 else .7 if g.area*11300<1200 else .4 if g.area*11300<3500 else .22),geometry=mapping(g)) for s,g in R]),open(B+'/out/dun13.geojson','w'))
        r=subprocess.run([B+'/node/node_modules/.bin/mapshaper','-i',B+'/out/dun13.geojson','name=d','snap','snap-interval=0.0015','-clean','gap-fill-area=30km2','sliver-control=0','-simplify','weighted','variable','keep-shapes','percentage=k','-filter-fields','d','-o',B+'/out/local13.json','format=topojson','quantization=60000'],capture_output=True,text=True);print(r.stderr[-300:],round(time.time()-T))
