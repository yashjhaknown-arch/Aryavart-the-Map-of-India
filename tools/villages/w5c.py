# streets: 1/8-degree cells, varint-coded, gzipped, packed along a Hilbert curve -> site/r/N.bin + out/roads.json
import sys,glob,pyarrow.parquet as pq,pyarrow as pa,numpy as np,shapely,gzip,time,os,json,re,unicodedata as U,pickle
from multiprocessing import Pool
B,O=sys.argv[1:3];LIM=int(sys.argv[3]) if len(sys.argv)>3 else 0;CL={'motorway':0,'trunk':0,'primary':1,'secondary':2,'tertiary':3,'residential':4,'living_street':4,'unclassified':4,'unknown':5,'service':5,'track':6,'path':6}
TOL=float(os.environ.get('TOL','1.6'))
Q=4e4  # 2.5e-5 degree, under 3 m
def vi(a):  # zigzag + LEB128, vectorised
  a=np.asarray(a,np.int64);u=((a<<1)^(a>>63)).astype(np.uint64);n=np.ones(len(u),int)
  for k in(7,14,21,28): n+=(u>>np.uint64(k))>0
  e=np.cumsum(n);o=np.zeros(e[-1] if len(e) else 0,np.uint8);s=e-n
  for k in range(5):
    m=n>k;o[s[m]+k]=((u[m]>>np.uint64(7*k))&np.uint64(127)).astype(np.uint8)|((n[m]>k+1).astype(np.uint8)<<7)
  return o.tobytes()
def split(f):
  t=pq.read_table(f);x=t['x'].to_numpy();y=t['y'].to_numpy();r=np.floor((y-6)*8).astype(int);k=r*400+np.floor((x-68)*8).astype(int);t=t.append_column('k',pa.array(k)).drop_columns(['x','y']);b=r//4
  for z in np.unique(b): os.makedirs(f'{B}/out/rb/{z}',exist_ok=True);pq.write_table(t.filter(pa.array(b==z)),f'{B}/out/rb/{z}/{os.path.basename(f)}',compression='lz4')
def band(z):
  t=pq.read_table(f'{B}/out/rb/{z}');k=t['k'].to_numpy();o=np.argsort(k,kind='stable');k=k[o];c=np.r_[0,np.flatnonzero(np.diff(k))+1,len(k)];return [cell((int(k[a]),[t.take(pa.array(o[a:e]))])) for a,e in zip(c[:-1],c[1:])]
asc=lambda s:s if isinstance(s,str) and s.isascii() else None
def hv(x,y,bits=11):  # vectorised Hilbert index
  x=np.clip(x,0,2**bits-1).astype(np.int64);y=np.clip(y,0,2**bits-1).astype(np.int64);d=np.zeros(len(x),np.int64);s=1<<(bits-1);n=(1<<bits)-1
  while s:
    rx=(x&s)>0;ry=(y&s)>0;d+=s*s*((3*rx)^ry);f=~ry&rx;x=np.where(f,n-x,x);y=np.where(f,n-y,y);x,y=np.where(~ry,y,x),np.where(~ry,x,y);s>>=1
  return d
def cell(a):
  k,L=a;t=pa.concat_tables(L);cy,cx=divmod(k,400);g=shapely.from_wkb(t['g'].to_numpy());c=np.array([CL.get(z,5) for z in t['c'].to_pylist()]);nm=[asc(n) for n in t['n'].to_pylist()]
  p,ix=shapely.get_coordinates(g,return_index=True);q=np.round((p-[68+cx/8,6+cy/8])*Q).astype(np.int64)
  keep=np.r_[True,(np.diff(ix)!=0)|(np.diff(q,axis=0)!=0).any(1)];q=q[keep];ix=ix[keep]
  x0=np.r_[0,np.flatnonzero(np.diff(ix))+1];x1=np.r_[x0[1:],len(q)]-1;ok=x1>x0;sg=ix[x0][ok];x0=x0[ok];x1=x1[ok]
  names=sorted({n for n in nm if n});ni={n:i+1 for i,n in enumerate(names)};c=c[sg];w=np.array([ni.get(nm[i],0) for i in sg],np.int64);tag=(c+8*w)
  o=np.lexsort((hv(q[x0,0]//4,q[x0,1]//4),c)) if len(x0) else np.array([],int);x0,x1,tag=x0[o],x1[o],tag[o]
  e=(q[:,0]+500000)*4000000+(q[:,1]+500000);A=e[x0].tolist();Z=e[x1].tolist();T=tag.tolist();at={}
  for i in range(len(A)-1,-1,-1): at.setdefault((A[i],T[i]),[]).append(i);at.setdefault((Z[i],T[i]),[]).append(i)
  used=bytearray(len(A));O=[];F=[];H=[]
  for i in range(len(A)):
    if used[i]: continue
    j=i;h=1;end=Z[i] if at.get((Z[i],T[i])) else Z[i];rev=0
    # start from whichever end cannot be continued, so the chain runs longer
    if sum(1 for u in at[(Z[i],T[i])] if not used[u])<2: rev=1;end=A[i]
    while True:
      used[j]=1;O.append(j);F.append(rev);H.append(h);h=0;S=at.get((end,T[i]));n=-1
      while S:
        u=S.pop()
        if not used[u]: n=u;break
      if n<0: break
      j=n;rev=0 if A[j]==end else 1;end=Z[j] if not rev else A[j]
  O=np.array(O,np.int64);F=np.array(F,bool);H=np.array(H,bool);n=x1[O]-x0[O]+1;m=n-(~H);st=np.where(F,x1[O],x0[O])+np.where(H,0,np.where(F,-1,1));dr=np.where(F,-1,1)
  pos=np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m);q=q[np.repeat(st,m)+pos*np.repeat(dr,m)];hh=np.flatnonzero(H);cnt=np.add.reduceat(m,hh) if len(hh) else m;
  if TOL and len(cnt):  # junctions on a straight road add nothing: drop points that move the line by under 4-5 m
    z=shapely.simplify(shapely.linestrings(q.astype(float),indices=np.repeat(np.arange(len(cnt)),cnt)),TOL,preserve_topology=False);q,j=shapely.get_coordinates(z,return_index=True);q=q.astype(np.int64);cnt=np.bincount(j,minlength=len(cnt))
  d=np.diff(q,axis=0,prepend=[[0,0]]);tg=tag[O][H]
  s=json.dumps(names,separators=(',',':')).encode();b=vi([len(cnt),len(s)])+s+vi(cnt)+vi(tg&7)+vi(tg>>3)+vi(d[:,0])+vi(d[:,1]);return k,gzip.compress(b,9,mtime=0),len(cnt)
def hil(x,y,n=512):
  d=0;s=n//2
  while s: 
    rx=(x&s)>0;ry=(y&s)>0;d+=s*s*((3*rx)^ry)
    if not ry:
      if rx:x=n-1-x;y=n-1-y
      x,y=y,x
    s//=2
  return d
if __name__=='__main__':
  T=time.time();F=sorted(glob.glob(B+'/out/rd/*.parquet'))
  with Pool(4) as p:
    if not os.path.exists(B+'/out/rb'): p.map(split,F,chunksize=1);print('split',time.time()-T,flush=True)
    Z=sorted(os.listdir(B+'/out/rb'),key=int);Z=Z[LIM:LIM+3] if LIM else Z;R=[]
    for r in p.imap_unordered(band,Z,chunksize=1): R+=r;print(len(R),round(sum(len(q[1]) for q in R)/1e6,1),'MB',round(time.time()-T),flush=True)
  R.sort(key=lambda a:hil(a[0]%400,a[0]//400));print('max cell',max(len(r[1]) for r in R)/1e6,'segments',sum(r[2] for r in R))
  if LIM: sys.exit()
  os.makedirs(O+'/r',exist_ok=True);tgt=float(os.environ.get('PK','1.2'))*1e6;pk=[];cur=b'';X={}
  for k,z,_ in R:
    if cur and len(cur)+len(z)>tgt: pk.append(cur);cur=b''
    X[k]=[len(pk),len(cur),len(z)];cur+=z
  pk.append(cur)
  for i,b in enumerate(pk): open(f'{O}/r/{i}.bin','wb').write(b)
  json.dump(X,open(B+'/out/roads.json','w'));print('packs',len(pk),'largest',max(map(len,pk))/1e6,time.time()-T)
