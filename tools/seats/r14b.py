# census totals per assembly seat, Lok Sabha seat, district, state, India -> site/data/census.json (packed text)
import json,gzip,pickle,sys,collections,numpy as np,pandas as pd
B,O=sys.argv[1:3];sys.argv=[sys.argv[0],B,O]
src=open('../tools/villages/w7.py').read();exec(src[src.index('import numpy'):src.index('def packs')].replace('B,O=sys.argv[1:3];',''))
D=pd.read_pickle(B+'/out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv')
FL=[c for c in D.columns if c[0]=='_'];S=pickle.load(open(B+'/out12/pt13.pkl','rb'));K=pickle.load(open(B+'/out/key13.pkl','rb'))
t=json.load(open(O+'/data/seats.json'));P={g['properties']['i']:g['properties'] for g in t['objects']['ac']['geometries']};LS={g['properties']['i']:g['properties'] for g in t['objects']['pc']['geometries']}
sh=np.where(D.grp.notna()&(D.tp>0),D.kp/D.tp,1.0);urb=(D.index.values>='800000')
X=pd.DataFrame(index=D.index);X['p']=D.kp.fillna(0)
for c in 'hh f m6 f6 sc st ml fl wm wf mw cl al hi area sown irr fo'.split(): X[c]=(D[c].fillna(0)*sh)
ok=D.p01.notna()&(D.p01>0)&(D.tp>0);X['p0']=np.where(ok,D.p01*sh,0);X['p1']=np.where(ok,D.kp,0);X['up']=np.where(urb,X.p,0);X['nt']=(urb&(X.p>0)).astype(float);X['nv']=(~urb&(X.p>0)).astype(float);X['hr']=np.where(urb,0,X.hh)
rec=(~urb)&D._pri.notna().values;X['rp']=np.where(rec,X.p,0);X['ra']=np.where(rec,X.area,0)
pw=rec&(D.pw>0).values;X['wq']=np.where(pw,X.p,0);X['wh']=np.where(pw,D.pw.fillna(0)*X.p,0)
for c in FL: X[c]=np.where(rec,D[c].fillna(0)*X.p,0)
# split big towns so that seat totals of town people agree with the published seat shares
E=[(q,i,w) for q,l in S.items() if q in X.index for i,w in l];q=np.array([e[0] for e in E]);i=np.array([e[1] for e in E]);w=np.array([e[2] for e in E],float);T=pd.DataFrame(dict(q=q,i=i,w=w))
T['up']=X.up.reindex(T.q).values;tg=pd.Series({k:(v.get('p') or 0)*(v.get('u') or 0)/100 for k,v in P.items()});m=T.groupby('q').w.transform('size')>1
for _ in range(12):
  T['w']/=T.groupby('q').w.transform('sum');cur=(T.w*T.up).groupby(T.i).transform('sum');f=(T.i.map(tg)/cur.replace(0,np.nan)).clip(.5,2).fillna(1);T.loc[m,'w']*=f[m]
T['w']/=T.groupby('q').w.transform('sum')
def agg(q,g,w):
  Y=X.reindex(q).values*np.asarray(w)[:,None];return pd.DataFrame(Y,columns=X.columns).groupby(np.asarray(g)).sum()
AC=agg(T.q.values,T.i.values,T.w.values);print('seats',len(AC),'people',AC.p.sum()/1e6)
c=pd.DataFrame(dict(p=pd.Series({k:v.get('p') or 0 for k,v in P.items()}),l=pd.Series({k:v.get('l') for k,v in P.items()}),s=pd.Series({k:v.get('s') for k,v in P.items()}),u=pd.Series({k:v.get('u') for k,v in P.items()}))).join(AC[['p','ml','fl','m6','f6','sc','up']],rsuffix='_').astype(float)
r=c.p_/c.p;print('population vs published seat figure: within 5%',(abs(r-1)<.05).mean(),'10%',(abs(r-1)<.1).mean(),'25%',(abs(r-1)<.25).mean());lt=100*(c.ml+c.fl)/(c.p_-c.m6-c.f6);print('literacy abs diff median',(lt-c.l).abs().median(),'p95',(lt-c.l).abs().quantile(.95),'SC',(100*c['sc']/c.p_-c.s).abs().median(),'urban',(100*c.up/c.p_-c.u).abs().describe()[['50%','max']].tolist())
bad=c[(abs(r-1)>=.25)];print(len(bad),collections.Counter(x[:2] for x in bad.index).most_common(12));print(bad.head(8)[['p','p_','l']])
pickle.dump((AC,X,T,FL),open(B+'/out12/ac_m.pkl','wb'))
# ---- output
pp=pd.Series({k:(v.get('p') or 0) for k,v in P.items()},dtype=float);AC=AC.reindex(list(P)).fillna(0);r=AC.p/pp;fb=(r<.5)|(r>1.8)|~(pp>0);print('seats with only basic figures',fb.sum(),list(AC.index[fb])[:40])
AC=AC.mul((1/r).where(~fb,0),axis=0)
x=pd.Series({k:v.get('x') or 940 for k,v in P.items()})
for c_,v in dict(p=pp,f=pp*x/(1000+x),sc=pp*pd.Series({k:v.get('s') or 0 for k,v in P.items()})/100,st=pp*pd.Series({k:v.get('b') or 0 for k,v in P.items()})/100,up=pp*pd.Series({k:v.get('u') or 0 for k,v in P.items()})/100).items(): AC.loc[fb,c_]=v[fb]
nk=pd.Series({q:s for s,(tv,_) in K.items() for q in tv if q});nk=nk[~nk.index.duplicated()] if nk.index.has_duplicates else nk
pc=json.load(open(O+'/data/ls.json')) if 0 else None
lsid=pd.Series({k:v.get('q') or v.get('k') for k,v in P.items()})
Y=X.copy();Y['s']=nk.reindex(Y.index).values

# a city that lies in several districts is shared out by area (Hyderabad district keeps its official total)
import collections,sys as _s;_s.path.insert(0,B);from w10a import polys
wh_=collections.defaultdict(set)
for s_,(tv,_) in K.items():
  for q in tv:
    if q and q!='000000': wh_[q].add(s_)
sp={q:x for q,x in wh_.items() if len(x)>1};ar={}
for s_ in {z for x in sp.values() for z in x}:
  t_=json.loads(gzip.open(f'{B}/out/w13/{s_}.gz').read());V_=t_['objects']['v']['geometries'];ix=[i for i,q in enumerate(K[s_][0]) if q in sp]
  for i,g in zip(ix,polys(t_,[V_[i] for i in ix])): ar[K[s_][0][i],s_]=ar.get((K[s_][0][i],s_),0)+(g.area if g is not None else 0)
rows=[];mix=collections.Counter()
for q,x in sp.items():
  if q not in X.index: continue
  w={z:ar[q,z] for z in x};T_=sum(w.values()) or 1;w={z:v/T_ for z,v in w.items()}
  if q=='802918': h=(3943323-217910)/X.p[q];o=1-w['ts-hyderabad'];w={z:(h if z=='ts-hyderabad' else v/o*(1-h)) for z,v in w.items()}
  if q=='800441': # Delhi's city: by the people of the seats of each district, not by area
    import relab
    of={f'dl-{n}':'dl-'+d.lower().replace(' ','-') for d,l in relab.DELHI.items() for n in l};e=T[T.q==q];w=e.groupby(e.i.map(of)).w.sum().to_dict();assert set(w)<=set(x) and abs(sum(w.values())-1)<1e-6,(set(w)-set(x),sum(w.values()));print('Delhi',{z:int(v*X.p[q]) for z,v in w.items()})
  for z,v in w.items(): rows.append(dict(X.loc[q]*v,s=z));mix[z]+=X.p[q]*v
DS=pd.concat([Y[~Y.index.isin(sp)].dropna(subset=['s']),pd.DataFrame(rows)]).groupby('s').sum();DS['es']=[int(mix[z]>.1*p) for z,p in zip(DS.index,DS.p)];print('estimated districts',DS[DS.es>0].p.round().to_dict());SG=Y.dropna(subset=['s']);SG=SG.assign(s=[z[:2] for z in SG.s]).groupby('s').sum();IN=X.sum()
pickle.dump((AC,fb,DS,SG,IN,FL),open(B+'/out12/agg_m.pkl','wb'));print('districts',len(DS),'states',len(SG),'India',IN.p/1e6);print(SG.p.round(-3).to_dict())
