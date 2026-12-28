import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, os, inspect, time, sys, concurrent.futures as cf, pickle, collections
fs.initialize_s3(fs.S3LogLevel.Off,tls_ca_file_path=os.environ.get('SSL_CERT_FILE','/etc/ssl/certs/ca-certificates.crt')) if 'tls_ca_file_path' in str(inspect.signature(fs.initialize_s3)) else None
t0=time.time(); s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'))
G=pickle.load(open(sys.argv[1],'rb')); byf=collections.defaultdict(list)
for p,g,n in G: byf[p].append(g)
C=collections.Counter(); R=[]
def one(a):
    p,g=a; f=pq.ParquetFile(s.open_input_file(p)); t=f.read_row_group(g,columns=['geometry','names','source_tags','subtype','class','bbox'])
    sub=t['subtype']; c=collections.Counter(zip(sub.to_pylist(),t['class'].to_pylist()))
    m=pc.and_(pc.is_in(sub,value_set=__import__('pyarrow').array(['power','transit','airport'])),pc.invert(pc.is_in(t['class'],value_set=__import__('pyarrow').array(['power_tower','power_pole','power_line','minor_line','cable','bus_stop','platform','insulator','parking','bicycle_parking','bus_route']))))
    return c,t.filter(m).to_pylist()
with cf.ThreadPoolExecutor(10) as ex:
    for c,r in ex.map(one,[(p,g) for p,v in byf.items() for g in v]): C+=c; R+=r
print(time.time()-t0,len(R)); print([x for x in C.most_common(400) if x[0][0] in('power','transit','airport','bridge')])
pickle.dump(R,open(sys.argv[2],'wb'))
