# dams, weirs and barrages of the open map over India
import pyarrow.fs as fs,pyarrow.parquet as pq,pyarrow as pa,os,sys,pickle,time,collections
from multiprocessing import Pool
T0=time.time();G=pickle.load(open('out/dv/inf.pkl','rb'))
def init():
  global s
  s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),request_timeout=60)
def job(a):
  for t in range(4):
    try:
      f=pq.ParquetFile(s.open_input_file(a[0]),pre_buffer=True);T=f.read_row_groups([a[1]],columns=['class','subtype']);c=T['class'].to_pylist();z=T['subtype'].to_pylist()
      if not any(x=='water' or y in('dam','weir') for x,y in zip(z,c)):return collections.Counter(z),None
      T=f.read_row_groups([a[1]],columns=['id','class','subtype','names','source_tags','wikidata','geometry','bbox']);m=pa.array([x=='water' or y in('dam','weir') for x,y in zip(z,c)]);return collections.Counter(z),T.filter(m)
    except Exception as e:
      if t==3:return str(e)[:100],None
      time.sleep(2*t+1)
if __name__=='__main__':
  C=collections.Counter();O=[]
  with Pool(12,init) as p:
    for k,(c,t) in enumerate(p.imap_unordered(job,G)):
      if isinstance(c,str):print('ERR',c);continue
      C+=c
      if t is not None:O.append(t)
      if k%100==0:print(k,len(G),sum(len(x) for x in O),round(time.time()-T0),flush=True)
  T=pa.concat_tables(O,promote_options='default');b=T['bbox'].combine_chunks();x=b.field('xmin').to_pylist();y=b.field('ymin').to_pylist();T=T.filter(pa.array([68<a<97.5 and 6.5<c<37.2 for a,c in zip(x,y)]))
  pq.write_table(T,'rv/ovdam.parquet');print('done',len(T),round(time.time()-T0));print(C.most_common(20));print(collections.Counter(zip(T['subtype'].to_pylist(),T['class'].to_pylist())).most_common(20))
