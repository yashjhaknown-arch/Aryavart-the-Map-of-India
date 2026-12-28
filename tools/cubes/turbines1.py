import pyarrow.fs as fs, pyarrow.parquet as pq, os, inspect, time, sys, concurrent.futures as cf, pickle
fs.initialize_s3(fs.S3LogLevel.Off,tls_ca_file_path=os.environ.get('SSL_CERT_FILE','/etc/ssl/certs/ca-certificates.crt')) if 'tls_ca_file_path' in str(inspect.signature(fs.initialize_s3)) else None
t0=time.time()
s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'))
P='overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=infrastructure/'
L=[f for f in s.get_file_info(fs.FileSelector(P))]; print(len(L),sum(f.size for f in L)/1e9,time.time()-t0)
f0=pq.ParquetFile(s.open_input_file(L[0].path)); print([ (c.name) for c in f0.schema_arrow])
def groups(f):
    p=pq.ParquetFile(s.open_input_file(f.path)); out=[]
    names=[p.schema.column(i).path for i in range(len(p.schema))]
    ix={n:names.index(n) for n in('bbox.xmin','bbox.xmax','bbox.ymin','bbox.ymax')}
    for g in range(p.metadata.num_row_groups):
        r=p.metadata.row_group(g); st={n:r.column(i).statistics for n,i in ix.items()}
        if st['bbox.xmin'].min<97.5 and st['bbox.xmax'].max>68 and st['bbox.ymin'].min<37.2 and st['bbox.ymax'].max>6.5: out.append((f.path,g,r.num_rows))
    return out
with cf.ThreadPoolExecutor(8) as ex: G=[x for y in ex.map(groups,L) for x in y]
print(len(G),sum(g[2] for g in G),time.time()-t0); pickle.dump(G,open(sys.argv[1],'wb'))
