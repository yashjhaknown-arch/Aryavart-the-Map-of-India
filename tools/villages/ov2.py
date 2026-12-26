# the streets inside India, part by part -> out/rd/*.parquet
import pyarrow.fs as fs,pyarrow.parquet as pq,pyarrow as pa,shapely,numpy as np,os,sys,pickle,time,collections
from multiprocessing import Pool
B=sys.argv[1]
def init():
  global s,IND
  s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),request_timeout=60)
  IND=pickle.load(open(B+'/out/ind.pkl','rb'));shapely.prepare(IND)
def job(a):
  p,rs=a;o=f"{B}/out/rd/{abs(hash((os.path.basename(p),rs[0])))}.parquet";n=0
  for t in range(4):
    try: f=pq.ParquetFile(s.open_input_file(p),pre_buffer=True);T=f.read_row_groups(rs,columns=['geometry','class','subtype','names.primary','bbox.xmin','bbox.ymin']);break
    except Exception as e:
      if t==3: return ('ERR',str(e)[:90],a)
      time.sleep(2*t+1)
  bb=T['bbox'].combine_chunks();x=bb.field('xmin').to_numpy(zero_copy_only=False);y=bb.field('ymin').to_numpy(zero_copy_only=False);c=np.array(T['class'].to_pylist(),object);st=np.array(T['subtype'].to_pylist(),object)
  m=(st=='road')&(x>68)&(x<97.5)&(y>6.5)&(y<37.2)&~np.isin(c,['footway','steps','cycleway','bridleway','pedestrian']);i=np.where(m)[0]
  if not len(i): return (0,{},None)
  k=shapely.contains_xy(IND,x[i],y[i]);i=i[k]
  if not len(i): return (0,{},None)
  g=shapely.simplify(shapely.from_wkb(T['geometry'].take(pa.array(i)).to_numpy(zero_copy_only=False)),8e-5);nm=T['names'].combine_chunks().field('primary').take(pa.array(i))
  pq.write_table(pa.table(dict(g=pa.array(shapely.to_wkb(g)),c=pa.array(c[i].tolist()),n=nm,x=pa.array(x[i]),y=pa.array(y[i]))),o,compression='zstd');v=collections.Counter(c[i].tolist());pts=int(shapely.get_num_coordinates(g).sum())
  return (len(i),v,pts)
if __name__=='__main__':
  import json;from shapely.geometry import shape
  try: IND=pickle.load(open(B+'/out/ind.pkl','rb'))
  except Exception:
    P=[shape(f['geometry']).buffer(0) for f in json.load(open(B+'/dl/rel/pc2024.geojson'))['features']];IND=shapely.simplify(shapely.union_all(P),.002).buffer(.003);pickle.dump(IND,open(B+'/out/ind.pkl','wb'))
  A=pickle.load(open(B+'/out/ov_groups.pkl','rb'));d=collections.defaultdict(list)
  for p,r in A:d[p].append(r[0])
  J=[(p,R[i:i+6]) for p,R in d.items() for i in range(0,len(R),6)];T=time.time();n=pts=0;C=collections.Counter();bad=[]
  with Pool(6,init) as p:
    for q,(k,c,z) in enumerate(p.imap_unordered(job,J)):
      if k=='ERR': bad.append(z);print(c,flush=True);continue
      n+=k;C.update(c);pts+=z or 0
      if q%25==0: print(q,len(J),n,pts,round(time.time()-T),flush=True)
  print('DONE',n,pts,C.most_common(),'bad',len(bad),time.time()-T);pickle.dump(bad,open(B+'/out/rd_bad.pkl','wb'))
