# list the row groups over India for a theme
import pyarrow.fs as fs,pyarrow.parquet as pq,os,sys,inspect,pickle,time
from concurrent.futures import ThreadPoolExecutor
T=time.time();s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),request_timeout=60)
for t,o in(('theme=base/type=infrastructure','inf'),('theme=base/type=land_use','lu')):
  P='overturemaps-us-west-2/release/2026-12-16.0/'+t+'/';F=[f for f in s.get_file_info(fs.FileSelector(P)) if f.size]
  def g(f):
    m=pq.ParquetFile(s.open_input_file(f.path)).metadata;n=m.row_group(0).num_columns;ix={m.row_group(0).column(i).path_in_schema:i for i in range(n)};R=[]
    for r in range(m.num_row_groups):
      q=m.row_group(r);v=lambda k,a:getattr(q.column(ix['bbox.'+k]).statistics,a)
      if v('xmin','min')<97.5 and v('xmax','max')>68 and v('ymin','min')<37.2 and v('ymax','max')>6.5: R.append((r,q.num_rows,q.total_byte_size))
    return f.path,R,list(ix)
  with ThreadPoolExecutor(24) as p: L=list(p.map(g,F))
  A=[(p,r[0]) for p,R,_ in L for r in R];print(o,'groups',len(A),'rows M',sum(r[1] for _,R,_ in L for r in R)/1e6,'GB',sum(r[2] for _,R,_ in L for r in R)/1e9,round(time.time()-T));pickle.dump(A,open(f'out/dv/{o}.pkl','wb'));print(L[0][2])
