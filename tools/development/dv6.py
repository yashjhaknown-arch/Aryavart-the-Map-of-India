# motorways, national highways, railways and metro lines by district -> out/dv/lines.pkl
import pyarrow.parquet as pq,glob,os,numpy as np,shapely,pickle,time,collections,sys
from multiprocessing import Pool
from topo import feats
T0=time.time();D=list(feats('./site/data/local.json'));ID=[p['i'] for p,_ in D];G=np.array([g for _,g in D],object)
def load(f):
    t=pq.read_table(f,columns=['class','subtype','routes','road_flags','rail_flags','names','geometry'] if 'names' in pq.read_schema(f).names else ['class','subtype','routes','road_flags','rail_flags','names.primary','geometry']);o=[]
    nm=t.column(5).to_pylist();nm=[x['primary'] if isinstance(x,dict) else x for x in nm]
    for c,s,r,fl,rl,n,g in zip(t['class'].to_pylist(),t['subtype'].to_pylist(),t['routes'].to_pylist(),t['road_flags'].to_pylist(),t['rail_flags'].to_pylist(),nm,t['geometry'].to_pylist()):
        w={v for x in (fl or [])+(rl or []) for v in x['values'] or []};nh=[(x.get('ref') or '',x.get('name') or '') for x in r or [] if x.get('network')=='IN:NH'];uc='is_under_construction' in w
        if s=='rail':
            if w&{'is_abandoned','is_disused'}:continue
            k=('mu' if uc else 'm') if c in('subway','light_rail','monorail') else ('ru' if uc else 'r') if c in('standard_gauge','narrow_gauge','broad_gauge','unknown') else None
            if c=='unknown' and not uc:k=None
        else:
            k='xu' if c=='motorway' and uc else 'x' if c=='motorway' else 'nu' if uc and (nh or c=='trunk') else 'n' if nh else None
        if k:o.append((k,n or (nh[0][1] if nh else ''),nh[0][0] if nh else '',g))
    return o
def dist(a):
    i,L=a;g=G[i];y=g.centroid.y;fx=np.cos(np.radians(y));o={}
    tr=lambda q:shapely.transform(q,lambda c:np.c_[c[:,0]*fx,c[:,1]]*111.32)
    P=tr(g)
    for k,ls in L.items():
        q=tr(shapely.from_wkb(ls));u=shapely.intersection(shapely.union_all(shapely.buffer(q,.1,quad_segs=2,cap_style='flat')),P);o[k]=u.area/.2
    return ID[i],o
if __name__=='__main__':
    F=[f for f in glob.glob('out/dv/seg/*.parquet') if os.path.getsize(f)>0]
    with Pool(4) as p:S=[x for r in p.imap_unordered(load,F,chunksize=20) for x in r]
    print(len(S),collections.Counter(x[0] for x in S),round(time.time()-T0),flush=True);pickle.dump(S,open('out/dv/lines.pkl','wb'))
    g=shapely.from_wkb([x[3] for x in S]);tr=shapely.STRtree(G);a,b=tr.query(g,predicate='intersects');B=collections.defaultdict(lambda:collections.defaultdict(list))
    for i,j in zip(a,b):
        k=S[i][0];B[j][k].append(S[i][3])
        if k=='x':B[j]['n'].append(S[i][3])
    print('pairs',len(a),round(time.time()-T0),flush=True)
    with Pool(4) as p:R=dict(p.imap_unordered(dist,[(i,{k:v for k,v in L.items()}) for i,L in B.items()],chunksize=8))
    pickle.dump(R,open('out/dv/len.pkl','wb'));t=collections.Counter()
    for v in R.values():t.update(v)
    print({k:round(v) for k,v in t.items()},len(R),round(time.time()-T0))
