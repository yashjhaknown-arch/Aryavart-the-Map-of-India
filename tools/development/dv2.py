# loads those parts -> out/dv/*.parquet
import pyarrow.fs as fs,pyarrow.parquet as pq,pyarrow as pa,shapely,numpy as np,os,sys,pickle,time,collections
from concurrent.futures import ThreadPoolExecutor
T0=time.time();o=sys.argv[1];s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),request_timeout=60)
A=pickle.load(open(f'out/dv/{o}.pkl','rb'));C=['id','geometry','names.primary','source_tags','subtype','class','wikidata','bbox.xmin','bbox.ymin']
def job(a):
  for t in range(4):
    try:return pq.ParquetFile(s.open_input_file(a[0]),pre_buffer=True).read_row_groups([a[1]],columns=C)
    except Exception as e:
      if t==3:raise
      time.sleep(2*t+1)
R=[];K=collections.Counter()
def filt(T):
  b=T['bbox'].combine_chunks();x=b.field('xmin').to_numpy(zero_copy_only=False);y=b.field('ymin').to_numpy(zero_copy_only=False);m=(x>68)&(x<97.5)&(y>6.5)&(y<37.2);c=np.array(T['class'].to_pylist(),object);st=np.array(T['subtype'].to_pylist(),object)
  K.update(zip(st[m],c[m]))
  if o=='inf':m&=(st=='airport')|np.isin(c,['plant','generator','pier','ferry_terminal','railway_station','subway_station'])|((st=='power')&(c=='substation'))
  else:m&=np.isin(c,['quarry','industrial','works','port','harbour','brownfield','construction','static_caravan','depot','salt_pond','plant_nursery'])|np.isin(st,['resource_extraction','transportation'])
  return T.filter(pa.array(m))
with ThreadPoolExecutor(10) as p:
  for T in p.map(job,A):R.append(filt(T))
T=pa.concat_tables(R);IND=pickle.load(open('out/ind.pkl','rb'));shapely.prepare(IND)
g=shapely.from_wkb(T['geometry'].to_pylist());m=shapely.intersects(IND,g);T=T.filter(pa.array(m));pq.write_table(T,f'out/dv/{o}.parquet');print(T.num_rows,round(time.time()-T0));print(K.most_common(45))
