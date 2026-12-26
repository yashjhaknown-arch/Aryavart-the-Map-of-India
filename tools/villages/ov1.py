# which parts of the open street map (Overture) lie over India -> out/ov_groups.pkl
import pyarrow.fs as fs,pyarrow.parquet as pq,time,os,sys
from concurrent.futures import ThreadPoolExecutor
T=time.time();px=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy');print('proxy',bool(px))
import inspect
fs.initialize_s3(fs.S3LogLevel.Off,tls_ca_file_path=os.environ.get('SSL_CERT_FILE','/etc/ssl/certs/ca-certificates.crt')) if 'tls_ca_file_path' in str(inspect.signature(fs.initialize_s3)) else None
s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=px)
P='overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment/'
F=[f for f in s.get_file_info(fs.FileSelector(P)) if f.size];print(len(F),sum(f.size for f in F)/1e9,'GB')
def g(f):
  m=pq.ParquetFile(s.open_input_file(f.path)).metadata;n=m.row_group(0).num_columns;ix={m.row_group(0).column(i).path_in_schema:i for i in range(n)};R=[]
  for r in range(m.num_row_groups):
    q=m.row_group(r);v=lambda k,a:getattr(q.column(ix['bbox.'+k]).statistics,a)
    if v('xmin','min')<97.5 and v('xmax','max')>68 and v('ymin','min')<37.2 and v('ymax','max')>6.5: R.append((r,q.num_rows,q.column(ix['geometry']).total_compressed_size))
  return f.path,R,list(ix)
with ThreadPoolExecutor(24) as p: L=list(p.map(g,F))
A=[(p,r) for p,R,_ in L for r in R];print('groups',len(A),'rows',sum(a[1][1] for a in A)/1e6,'M geom GB',sum(a[1][2] for a in A)/1e9,len({a[0] for a in A}),'files',time.time()-T)
import pickle;pickle.dump(A,open('out/ov_groups.pkl','wb'));print(L[0][2][:45])
