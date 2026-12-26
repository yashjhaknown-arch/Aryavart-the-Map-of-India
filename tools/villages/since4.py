# totals of the later facts for every seat, Lok Sabha seat, district, state and India -> data/since.json ; packs -> e/N.json ; index in local.json ; squeeze plain tables
import sys,os,re,json,gzip,glob,pickle,numpy as np,pandas as pd
B,O=sys.argv[1:3]
src=open('../tools/villages/w7.py').read();exec(src[src.index('AL=np'):src.index('r=json.load')])
H=['wt','jd','lp','pm','ay','nt','sg'];F=['wf','rd','pr','bu','te','bb','cs','bk','bc','at','ne','dr','pd','po','aw','sc'];O11=['awr','bus','mob','net','ban','atm','pow']
X=pd.read_pickle(B+'/out/s11.pkl');D=pd.read_pickle(B+'/out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');V=pd.read_pickle(B+'/out/paiv.pkl').reindex(X.index);print([c for c in D.columns if c[0]=='_'][:40])
ok=(X.hh>0).values&~X.urb.values;sh=X.sh.values;p=X.p.values.astype(float);Y=pd.DataFrame(index=X.index);z=lambda c,m=ok:np.where(m,np.nan_to_num(c),0.)
Y['hh']=z(X.hh*sh);Y['w']=z(p);Y['rp']=np.where(~X.urb,p,0)
for k in H: Y['h'+k]=z(X[k]*sh)
for k in F: Y['f'+k]=z((X['f'+k].fillna(0)>0)*p)
oc=ok&(D['_pow'].notna().values if '_pow' in D else True)
for k in O11: Y['o'+k]=z(D['_'+k].astype(float).values*p)
for i in range(10): v=V[i].values;m=~np.isnan(v)&~X.urb.values;Y[f's{i}']=np.where(m,np.nan_to_num(v)*p,0);Y[f'q{i}']=np.where(m,p,0)
Y['l12']=X.l12.fillna(0)*sh;Y['l23']=X.l23.fillna(0)*sh;Y['vv']=(~X.urb&(X.p>0)).astype(float);Y['rn']=((Y.vv>0)&X.ry.notna()).astype(float)
AC0,XX,T,FL=pickle.load(open(B+'/out/ac.pkl','rb'));m=pickle.load(open(B+'/out/ac2pc.pkl','rb'));K=pickle.load(open(B+'/out/key.pkl','rb'))
T=T[T.q.isin(Y.index)];Q=pd.DataFrame(Y.reindex(T.q).values*T.w.values[:,None],columns=Y.columns);AC=Q.groupby(T.i.values).sum();LS=AC.assign(s=[m.get(i) for i in AC.index]).dropna(subset=['s']).groupby('s').sum()
nk=pd.Series({q:s for s,(tv,_) in K.items() for q in tv if q});ZZ=Y.assign(s=nk.reindex(Y.index).values).dropna(subset=['s']);DS=ZZ.groupby('s').sum();SG=ZZ.assign(s=[x[:2] for x in ZZ.s]).groupby('s').sum()
C=json.load(open(O+'/data/census.json'));ids=json.loads(__import__('val7u').un(C[0]))['i']
ip=[i for i in ids if '-ls-' in i]
for q in('ch','dn','la','ld','an'):
  k=[i for i in ip if i[:2]==q]
  if len(k)==1 and q in SG.index: LS.loc[k[0]]=SG.loc[q]
for i,k in(('dn-ls-2',['dn-dadra-and-nagar-haveli']),('dn-ls-1',['dn-daman','dn-diu'])): LS.loc[i]=DS.loc[k].sum()
N=pickle.load(open(B+'/out/s11agg.pkl','rb'))['N'];pop=ZZ.groupby('s').rp.sum()+0;tp=D.kp.fillna(0).groupby(nk.reindex(D.index).values).sum()
wm=lambda I:pd.Series({c:np.average(N.loc[I,c].dropna(),weights=tp.reindex(N.loc[I,c].dropna().index)+1) if N.loc[I,c].notna().any() else np.nan for c in N})
NS=pd.DataFrame({s:wm([d for d in N.index if d[:2]==s]) for s in SG.index}).T;NI=wm(list(N.index));print('India district survey',NI.round(1).to_dict())
DS.index=['d-'+i for i in DS.index];SG.index=['s-'+i for i in SG.index];N.index=['d-'+i for i in N.index];NS.index=['s-'+i for i in NS.index];SG.loc['in']=Y.sum();NS.loc['in']=NI
R=pd.concat([AC,LS,DS,SG]).reindex(ids).fillna(0);NN=pd.concat([N,NS]).reindex(ids);J={}
pm=lambda a,b,lim=0:[int(round(1000*x/y)) if y>lim else -1 for x,y in zip(a,b)]
few=R.w<.25*R.rp  # too few villages surveyed to speak for the area
w=np.where(few,0,R.w);h=np.where(few,0,R.hh)
for k in H: J['+'+k]=pm(R['h'+k],h,50)
for k in F: J['+'+k]=pm(R['f'+k],w,200)
for k in O11: J['='+k]=pm(R['o'+k],w,200)
for i in range(10): J[f'*{i}']=[int(round(10*a/b)) if b>.25*c and b>200 else -1 for a,b,c in zip(R[f's{i}'],R[f'q{i}'],R.rp)]
J['cv']=pm(R.w,R.rp);J['l12']=[int(round(10*v)) for v in R.l12];J['l23']=[int(round(10*v)) for v in R.l23];J['rn']=[int(round(v)) for v in R.rn]
for c in NN: J['n'+c[1:].replace('_20','_')]=[int(round(10*v)) if v==v else -1 for v in NN[c]]
g=gzip.compress(json.dumps(dict(i=ids,v=J),separators=(',',':')).encode(),9,mtime=0);json.dump([b64(g)],open(O+'/data/since.json','w'));print('since MB',len(g)/1e6,list(J));I=ids.index('in');print({k:v[I] for k,v in J.items()});print('few',int((few&(R.rp>0)).sum()),[i for i,f in zip(ids,few&(R.rp>0)) if f and i[:2]=='s-'])
# packs
t=json.load(open(O+'/data/local.json'));S=sorted(K);ix,sz=packs([(s,open(f'{B}/out/x/{s}.gz','rb').read()) for s in S],1.4e6,O+'/e')
for q in t['objects']['d']['geometries']: q['properties']['e']=ix[q['properties']['i'][2:]]
json.dump(t,open(O+'/data/local.json','w'),separators=(',',':'));print('later packs',len(sz),sum(sz)/2**20)
# squeeze plain tables
a=b=0
for f in sorted(glob.glob(O+'/data/*.json')):
  n=os.path.basename(f)[:-5]
  if not(len(n)==2) : continue
  j=json.load(open(f))
  if isinstance(j,list) and len(j)==1 and isinstance(j[0],str): continue
  a+=os.path.getsize(f);json.dump([b64(gzip.compress(json.dumps(j,separators=(',',':'),ensure_ascii=False).encode(),9,mtime=0))],open(f,'w'));b+=os.path.getsize(f)
print('tables',a/1e6,'->',b/1e6);print('site bytes',sum(os.path.getsize(x) for x in glob.glob(O+'/**/*',recursive=True) if os.path.isfile(x)),'free',268435456-sum(os.path.getsize(x) for x in glob.glob(O+'/**/*',recursive=True) if os.path.isfile(x)))
