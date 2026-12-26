# loads roads and railways -> out/dv/seg/*.parquet
import pyarrow.fs as fs,pyarrow.parquet as pq,pyarrow as pa,shapely,numpy as np,os,sys,pickle,time,collections
from multiprocessing import Pool
T0=time.time();A=pickle.load(open('out/ov_groups.pkl','rb'));G=[(p,r[0]) for p,r in A]
def init():
  global s
  s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),request_timeout=60)
def job(a):
  o=f"out/dv/seg/{a[0][-22:-8].replace('/','_')}_{a[1]}.parquet"
  if os.path.exists(o):return 0
  for t in range(4):
    try:T=pq.ParquetFile(s.open_input_file(a[0]),pre_buffer=True).read_row_groups([a[1]],columns=['class','subtype','routes','road_flags','rail_flags','access_restrictions','names.primary','geometry','bbox.xmin','bbox.ymin']);break
    except Exception as e:
      if t==3:return str(e)[:80]
      time.sleep(2*t+1)
  b=T['bbox'].combine_chunks();x=b.field('xmin').to_numpy(zero_copy_only=False);y=b.field('ymin').to_numpy(zero_copy_only=False);c=np.array(T['class'].to_pylist(),object);st=np.array(T['subtype'].to_pylist(),object);rt=T['routes'].combine_chunks();hr=np.array([bool(v) for v in rt.to_pylist()]) if rt.null_count<len(rt) else np.zeros(len(rt),bool)
  m=(x>68)&(x<97.5)&(y>6.5)&(y<37.2)&((st=='rail')|np.isin(c,['motorway','trunk'])|((st=='road')&hr))
  if m.any():pq.write_table(T.filter(pa.array(m)),o)
  else:open(o,'w').close()
  return int(m.sum())
if __name__=='__main__':
  os.makedirs('out/dv/seg',exist_ok=True);i,n=int(sys.argv[1]),0;L=G[i::4];print(len(G),len(L))
  with Pool(4,init) as p:
    for k,r in enumerate(p.imap_unordered(job,L)):
      if isinstance(r,str):print('ERR',r)
      else:n+=r
      if k%50==0:print(k,n,round(time.time()-T0),flush=True)
  print('done',n,round(time.time()-T0))
