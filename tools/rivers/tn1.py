# tunnel pieces of roads and railways on the open map -> rv/tseg.pkl
import pyarrow.parquet as pq,glob,os,collections,time
from multiprocessing import Pool
T0=time.time()
def load(f):
    t=pq.read_table(f,columns=['class','subtype','routes','road_flags','rail_flags','names','geometry'] if 'names' in pq.read_schema(f).names else ['class','subtype','routes','road_flags','rail_flags','names.primary','geometry']);o=[]
    nm=t.column(5).to_pylist();nm=[x['primary'] if isinstance(x,dict) else x for x in nm]
    for c,s,r,fl,rl,n,g in zip(t['class'].to_pylist(),t['subtype'].to_pylist(),t['routes'].to_pylist(),t['road_flags'].to_pylist(),t['rail_flags'].to_pylist(),nm,t['geometry'].to_pylist()):
        F=(fl or [])+(rl or []);tb=[x['between'] for x in F if 'is_tunnel' in (x['values'] or [])]
        if not tb:continue
        w={v for x in F for v in x['values'] or []};o.append((s,c,n,[(x.get('ref'),x.get('name'),x.get('network')) for x in r or []],tb,sorted(w),g))
    return o
if __name__=='__main__':
    F=[f for f in glob.glob('out/dv/seg/*.parquet') if os.path.getsize(f)>0]
    with Pool(4) as p:S=[x for r in p.imap_unordered(load,F,chunksize=20) for x in r]
    import pickle;pickle.dump(S,open('rv/tseg.pkl','wb'));print(len(F),len(S),round(time.time()-T0));print(collections.Counter((x[0],x[1]) for x in S).most_common(20));print(collections.Counter(w for x in S for w in x[5]).most_common(12))
    print(collections.Counter(x[2] for x in S if x[2]).most_common(60))
