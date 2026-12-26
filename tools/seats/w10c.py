# people of every seat into data/census.json and data/seats.json
import json,gzip,pickle,sys,numpy as np,pandas as pd,shapely,io
B,O=sys.argv[1:3];sys.path.insert(0,B)
src=open('../tools/villages/w7.py').read();exec(src[src.index('AL=np'):src.index('def packs')])
from w10a import polys
AC,fb,DS,SG,IN,FL=pickle.load(open(B+'/out/agg.pkl','rb'));t=json.load(open(O+'/data/seats.json'));ga=t['objects']['ac']['geometries'];gp=t['objects']['pc']['geometries']
A=polys(t,ga);P=polys(t,gp);ip=[g['properties']['i'] for g in gp];T=shapely.STRtree([p if p is not None else shapely.Point(0,0) for p in P]);m={}
for g,p in zip(ga,A):
  i=g['properties']['i']
  if p is None: continue
  c=[(P[j].intersection(p).area,ip[j]) for j in T.query(p) if ip[j][:2]==i[:2]]
  if c: m[i]=max(c)[1]
L=AC.assign(s=[m.get(i) for i in AC.index]);bad=fb.groupby(L.s).mean();L=L.dropna(subset=['s']).groupby('s').sum()
for q in ('ch','dn','la','ld','an'):
  k=[i for i in ip if i[:2]==q]
  if len(k)==1: L.loc[k[0]]=SG.loc[q]
  elif k: print('several',q,k)
for i,k in(('dn-ls-2',['dn-dadra-and-nagar-haveli']),('dn-ls-1',['dn-daman','dn-diu'])):
  if all(x in DS.index for x in k): L.loc[i]=DS.loc[k].sum()
S0={g['properties']['i']:g['properties'] for g in gp};r=L.p/pd.Series({i:v.get('p') or np.nan for i,v in S0.items()});print('LS',len(L),'of',len(ip),'pop ratio',r.describe()[['min','50%','max']].tolist(),'missing',[i for i in ip if i not in L.index])
AC['fb']=fb.astype(int);AC['es']=0;L['es']=0;SG['es']=0;L['fb']=(bad.reindex(L.index).fillna(0)>.5).astype(int);DS.index=['d-'+i for i in DS.index];SG.index=['s-'+i for i in SG.index];SG.loc['in']=IN;SG['es']=0
R=pd.concat([AC,L,DS,SG]).fillna(0);C=[c for c in R.columns if c not in FL and c not in('wq','wh')]
V={c:[int(x) for x in R[c].round()] for c in C};V['pw']=[int(round(10*a/b)) if b else 0 for a,b in zip(R.wh,R.wq)]
for c in FL: V[c]=[int(round(1000*a/b)) if b>0 else -1 for a,b in zip(R[c],R.rp)]
z=gzip.compress(json.dumps(dict(i=list(R.index),v=V),separators=(',',':')).encode(),9,mtime=0);json.dump([b64(z)],open(O+'/data/census.json','w'));print('MB',len(z)/1e6,len(R),list(V))
# keep the quick figures on the maps in step
n=0
for g in ga+gp:
  p=g['properties'];i=p['i']
  if i not in R.index or R.fb[i] or not p.get('p'): continue
  q=R.loc[i];w=q.p-q.m6-q.f6;n+=1;p.update(s=round(100*q.sc/q.p,1),b=round(100*q.st/q.p,1),l=round(100*(q.ml+q.fl)/w,1),u=round(100*q.up/q.p,1),x=round(1000*q.f/(q.p-q.f)))
json.dump(t,open(O+'/data/seats.json','w'),separators=(',',':'),ensure_ascii=False);print('updated quick figures',n);q=R.loc['in'];print('India literacy',(q.ml+q.fl)/(q.p-q.m6-q.f6),{c:V[c][-1]/10 for c in FL});pickle.dump(m,open(B+'/out/ac2pc.pkl','wb'))
