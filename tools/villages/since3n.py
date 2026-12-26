# later facts per district -> out/x/<slug>.gz ; header JSON + byte columns
import sys,os,re,gzip,json,struct,pickle,collections,numpy as np,pandas as pd
from multiprocessing import Pool
B,O=sys.argv[1:3];ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else None
H=['wt','jd','lp','pm','ay','nt','sg'];F=['wf','rd','pr','bu','te','bb','cs','bk','bc','at','ne','dr','pd','po','aw','sc']
def load():
  global X,K,P,T;X=pd.read_pickle(B+'/out/s11.pkl');K=pickle.load(open(B+'/out/key13.pkl','rb'));P=pickle.load(open(B+'/out/s11agg.pkl','rb'))['P'];T=pickle.load(open(B+'/out/towns13.pkl','rb'))
def one(s):
  b=gzip.open(f'{B}/out/w9n/{s}.gz').read();n=struct.unpack('<I',b[:4])[0];J=json.loads(b[4:4+n]);tv,gc=K[s];x=X.reindex(tv);N=J['n'];assert N==len(tv),(s,N,len(tv))
  ok=(x.hh>0).values&~np.isin(np.arange(N),J['T']);ix=np.flatnonzero(ok);y=x.iloc[ix];C=[]
  for k in H: C.append(np.clip(np.round(100*y[k]/y.hh),0,100).fillna(0).astype(np.uint8).values)
  fl=np.array([y['f'+k].fillna(0).values>0 for k in F]) if len(ix) else np.zeros((len(F),0),bool)
  yr=x.ry.fillna(1999).clip(1999,2030).astype(int).values-1999
  li=[np.clip(np.round(10*x[c]/x.lc.replace(0,np.nan)),0,254).fillna(255).astype(np.uint8).values for c in('l12','l23')]
  G=J['d']['g'];pa=np.full((10,len(G)),255,np.uint8);h=0
  for i,g in enumerate(gc[:len(G)]):
    q=P.get(str(g))
    if q: pa[:,i]=[255 if v<0 else v for v in q];h+=1
  # winners for city ward lines that carry the same ward numbers
  cw={};U=T.get(s,[]);used=0
  for i,w in enumerate(J['d']['w']):
    if not w['n'] or w.get('y') or len(w['W'])<9 or any(z[2] for z in w['W']): continue
    nm=re.sub('[^a-z]','',w['n'].lower());no=[str(z[0]) for z in w['W']]
    for e in U:
      en=re.sub('[^a-z]','',e['n'].lower());rows=e['w'];side=re.search(r'(greater|heritage|north|south)',w['n'],re.I)
      if side: rows=[r for r in rows if r[0].lower().startswith(side[1].lower())]
      if e['y']==2023 or not(en[:4]==nm[:4] or side and en in nm or (en,nm) in(('ara','arrah'),)): continue
      m={re.sub(r'\D','',r[0]):r for r in rows}
      sn={a for a in no if a not in('','0','None')}
      if len(rows)==len(m) and set(m)==sn: cw[i]=[e['y'],[[m[a][1],m[a][2],m[a][3],m[a][4]] if a in m else ['','',0,''] for a in no]];used+=1
  U=[[e['n'],e['k'],e['ty'],e['i'],e['y'],e.get('p') or 0,[r if r[4] else r[:4] for r in e['w']]] for e in U]
  j=json.dumps(dict(n=N,g=len(G),u=U,c=cw),separators=(',',':'),ensure_ascii=False);assert j.isascii(),(s,re.findall('[^\x00-\x7f]+',j)[:4]);j=j.encode()
  z=gzip.compress(struct.pack('<I',len(j))+j+np.packbits(ok).tobytes()+b''.join(c.tobytes() for c in C)+np.packbits(fl,axis=1).tobytes()+yr.astype(np.uint8).tobytes()+li[0].tobytes()+li[1].tobytes()+pa.tobytes(),9,mtime=0);open(f'{B}/out/xn/{s}.gz','wb').write(z);v=pa.astype(float);v[v==255]=np.nan
  gi=np.array(J['G']);pv=np.where(gi[:,None]>=0,v.T[np.maximum(gi,0)] if len(G) else np.nan,np.nan) if len(G) else np.full((N,10),np.nan)
  return s,len(z),len(ix),h,len(G),used,len(U),pd.DataFrame(pv.astype(np.float32),index=tv)
if __name__=='__main__':
  os.makedirs(B+'/out/xn',exist_ok=True);load()
  with Pool(4) as p: R=p.map(one,sorted(ONLY or K),chunksize=8)
  print(len(R),'districts',sum(r[1] for r in R)/1e6,'MB gz; villages',sum(r[2] for r in R),'councils scored',sum(r[3] for r in R),'of',sum(r[4] for r in R),'ward maps named',sum(r[5] for r in R),[r[0] for r in R if r[5]],'towns',sum(r[6] for r in R))
  if ONLY:sys.exit()
  V=pd.concat([r[7] for r in R]);V=V[~V.index.duplicated()];V.to_pickle(B+'/out/paiv13.pkl')
