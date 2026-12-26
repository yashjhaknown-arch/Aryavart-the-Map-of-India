# village code + council code for every map area of every district file -> out/key.pkl {slug:(tv[],gpcode[])}
import sys,json,gzip,pickle,numpy as np,pandas as pd,collections
from scipy.spatial import cKDTree
B=sys.argv[1];M=pd.read_pickle(B+'/out/w1.pkl');tag=dict(pickle.load(open(B+'/out/tag.pkl','rb')));X=pickle.load(open(B+'/out/didx2.pkl','rb'));K={};bad=0;tot=0
UB=M[M.st.isin(['up','br'])];d=lambda s:json.loads(gzip.decompress(open(f'{B}/out/w/{s}.gz','rb').read()))
T={s:UB[UB.st==s].reset_index(drop=True) for s in('up','br')};TR={s:cKDTree(np.c_[t.x,t.y]) for s,t in T.items()}
from concurrent.futures import ProcessPoolExecutor
def one(s):
  t=d(s);V=t['objects']['v']['geometries']
  if s in tag: g=M.loc[tag[s]].drop_duplicates('tv');tv=g.tv.tolist();gp=g[['gp','gp2']].values;pop=g.t_pop2011.values;dist=0
  else:
    sc=t['transform']['scale'];tr=t['transform']['translate'];A=[np.cumsum(np.array(q),0)*sc+tr for q in t['arcs']]
    def ce(g):
      P=[r for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]) for r in p[:1]] if g.get('type') else []
      P=[np.vstack([A[i] if i>=0 else A[~i][::-1] for i in r]) for r in P]
      if not P: return 0,0
      r=max(P,key=len);x,y=r[:,0]-r[0,0],r[:,1]-r[0,1];c=x[:-1]*y[1:]-x[1:]*y[:-1];a=c.sum()
      return (r[0,0]+((x[:-1]+x[1:])*c).sum()/3/a,r[0,1]+((y[:-1]+y[1:])*c).sum()/3/a) if a else tuple(r.mean(0))
    S=T[s[:2]];D,ix=TR[s[:2]].query([ce(g) for g in V],k=3);best=[]
    for g,dd,ii in zip(V,D,ix):  # nearest whose population agrees, else nearest
      p=g['properties'].get('p');best.append(next((i for i,q in zip(ii,dd) if q<.004 and p and S.t_pop2011[i]==p),ii[0]))
    q=S.loc[best];tv=q.tv.tolist();gp=q[['gp','gp2']].values;pop=q.t_pop2011.values
  assert len(tv)==len(V),(s,len(tv),len(V));ok=sum(1 for g,p in zip(V,pop) if g['properties'].get('p') and g['properties']['p']==p);n=sum(1 for g in V if g['properties'].get('p'))
  C=[collections.Counter() for _ in t['d']['g']]
  for g,q in zip(V,gp):
    k=g['properties'].get('g')
    if k is not None:
      for i,c in enumerate(q):
        if c and c not in('nan','None'): C[k][c]+=2-i
  return s,tv,[c.most_common(1)[0][0] if c else None for c in C],ok,n,len(tv)-len(set(tv))
if __name__=='__main__':
  z=collections.Counter()
  with ProcessPoolExecutor(4) as p:
    for s,tv,g,ok,n,du in p.map(one,X,chunksize=12): K[s]=(tv,g);z['ok'+s[:2]]+=ok;z['n'+s[:2]]+=n;z['dup'+s[:2]]+=du
  for s in sorted({s[:2] for s in X}): print(s,z['ok'+s],z['n'+s],'dup',z['dup'+s],end='; ')
  pickle.dump(K,open(B+'/out/key.pkl','wb'))
