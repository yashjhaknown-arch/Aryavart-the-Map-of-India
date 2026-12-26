# the names of the tunnel pieces, with the stretch each name covers
import pyarrow.fs as fs,pyarrow.parquet as pq,os,pickle,glob,time,shapely,collections
from multiprocessing import Pool
T0=time.time();G={f"{p[-22:-8].replace('/','_')}_{r[0]}":(p,r[0]) for p,r in pickle.load(open('out/ov_groups.pkl','rb'))}
def init():
  global s
  s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),request_timeout=60)
def has(f):
  t=pq.read_table(f,columns=['road_flags','rail_flags']);n=0
  for a,b in zip(t['road_flags'].to_pylist(),t['rail_flags'].to_pylist()):
    if any('is_tunnel' in (x['values'] or []) for x in (a or [])+(b or [])):return True
  return False
def job(k):
  p,r=G[k]
  for t in range(4):
    try:
      T=pq.ParquetFile(s.open_input_file(p),pre_buffer=True).read_row_groups([r],columns=['id','class','subtype','routes','road_flags','rail_flags','names','geometry','bbox.xmin','bbox.ymin','sources']);o=[]
      R=T.select(['road_flags','rail_flags']).to_pylist();I=[i for i,q in enumerate(R) if any('is_tunnel' in (x['values'] or []) for x in (q['road_flags'] or [])+(q['rail_flags'] or []))]
      for q in T.take(I).to_pylist():
        if 68<q['bbox']['xmin']<97.5 and 6.5<q['bbox']['ymin']<37.2:o.append(q)
      return o
    except Exception as e:
      if t==3:return str(e)[:90]
      time.sleep(1+2*t)
if __name__=='__main__':
  F=[f for f in glob.glob('out/dv/seg/*.parquet') if os.path.getsize(f)>0]
  with Pool(4) as p:K=[os.path.basename(f)[:-8] for f,h in zip(F,p.map(has,F,chunksize=20)) if h]
  print('groups with tunnels',len(K),round(time.time()-T0),flush=True);O=[]
  with Pool(14,init) as p:
    for r in p.imap_unordered(job,K):
      if isinstance(r,str):print('ERR',r)
      else:O+=r
  pickle.dump(O,open('rv/tnm.pkl','wb'));print('done',len(O),collections.Counter(q['subtype'] for q in O),round(time.time()-T0))
  for q in O:
    if q['names'] and q['names'].get('rules') and 'Tunnel' in str(q['names']):print(q['names']);break
