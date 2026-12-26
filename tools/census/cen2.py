# census.json, first step: (1) places without a village record were counted as towns by the census, (2) Bhadrachalam town belongs to Telangana
import sys,pickle,numpy as np,pandas as pd,collections as C,json
B='./';sys.path.insert(0,B);import pk
c=pk.load(B+'bak14b/data/census.json');I={k:i for i,k in enumerate(c['i'])};V=c['v'];OLD={k:list(v) for k,v in V.items()}
AC,X,T,FL=pickle.load(open(B+'out12/ac_m.pkl','rb'));X=X[~X.index.duplicated()];S0,fb,DS,SG,IN,_=pickle.load(open(B+'out12/agg_m.pkl','rb'));m=pickle.load(open(B+'out12/ac2pc_m.pkl','rb'))
K=pickle.load(open(B+'out/key13.pkl','rb'));D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');D=D.reindex(X.index)
nk={}
for s,(tv,_) in K.items():
    for q in tv:
        if q:nk.setdefault(q,s)
s=pd.Series([nk.get(q,'??') for q in X.index],index=X.index);st=s.str[:2].values
rec=X.rp.values>0;zero=X[FL].sum(axis=1).values==0
bl=rec&zero&((X.area.values==0)|(X.p.values>=300))            # the census kept no village record
gr=rec&~zero&(X.area.values==0)&(X.p.values>=1000)&D.grp.notna().values&~np.isin(st,['br','jh','ar','nl','mn','mz','ml','as','sk'])   # census towns counted together with villages
CTO=pickle.load(open(B+'au/twdir.pkl','rb'))['ct'];nr=bl&~X.index.isin(CTO);ct=(bl|gr)&X.index.isin(CTO);pickle.dump(set(X.index[nr]),open(B+'au/nr.pkl','wb'));print('villages without a record',nr.sum(),X.p[nr].sum());print('places counted as towns',ct.sum(),X.p[ct].sum()/1e6,'alone',bl.sum(),'in a group',gr.sum())
X['ct']=ct
Y=pd.DataFrame(index=X.index);Y['up']=np.where(ct,X.p,0);Y['nt']=ct*1.;Y['nv']=-(ct*1.);Y['hr']=np.where(ct|nr,-X.hr,0);Y['rp']=np.where(ct|nr,-X.rp,0);Y['ra']=np.where(ct|nr,-X.ra,0);Y['wq']=np.where(ct|nr,-X.wq,0);Y['wh']=np.where(ct|nr,-X.wh,0)
for k in FL:Y[k]=np.where(ct|nr,-X[k],0)
W={k:DS for k in()}
# new sums: the old ones plus the changes, place by place
def agg(q,g,w):return pd.DataFrame(Y.reindex(q).values*np.asarray(w,float)[:,None],columns=Y.columns).groupby(np.asarray(g)).sum()
r=(AC.p.reindex(S0.index)/S0.p).replace([np.inf,-np.inf],np.nan);dA=agg(T.q.values,T.i.values,T.w.values).reindex(S0.index).fillna(0);dA=dA.mul((1/r).where(~fb,0),axis=0).fillna(0)
q=X.index[ct];dD=agg(q,s[q].values,np.ones(len(q)));dS=agg(q,s[q].str[:2].values,np.ones(len(q)));dI=Y.sum()
L0=S0.assign(s=[m.get(i) for i in S0.index]).dropna(subset=['s']);L0=L0.groupby('s').sum(numeric_only=True);dL=dA.assign(s=[m.get(i) for i in dA.index]).dropna(subset=['s']).groupby('s').sum()
for a in('ch','dn','la','ld','an'):
    k=[i for i in I if i.startswith(a+'-ls-')]
    if len(k)==1:L0.loc[k[0]]=SG.loc[a];dL.loc[k[0]]=dS.loc[a] if a in dS.index else 0
for i,k in(('dn-ls-2',['dn-dadra-and-nagar-haveli']),('dn-ls-1',['dn-daman','dn-diu'])):L0.loc[i]=DS.loc[k].sum();dL.loc[i]=dD.reindex(k).fillna(0).sum()
def put(id,old,ch):
    i=I[id];n=old[Y.columns]+ch
    for k in('up','nt','nv','hr','rp','ra'):V[k][i]=max(0,int(round(n[k])))
    V['pw'][i]=int(round(10*n.wh/n.wq)) if n.wq>0 else 0
    for k in FL:V[k][i]=int(round(1000*n[k]/n.rp)) if n.rp>0.5 else -1
# the old sums must give the old file again
def same(id,o):
    i=I[id];e=[k for k in('up','nt','nv','hr','rp','ra') if abs(V[k][i]-o[k])>1.01]+[k for k in FL if (V[k][i]!=(int(round(1000*o[k]/o.rp)) if o.rp>0 else -1))];return e
bad=C.Counter()
for id,o in list(S0.iterrows())+list(L0.iterrows())+[('d-'+a,b) for a,b in DS.iterrows()]+[('s-'+a,b) for a,b in SG.iterrows()]+[('in',IN)]:
    if id in I and not(id in fb.index and fb[id]):
        e=same(id,o)
        if e:bad[id[:2]+('ls' if '-ls-' in id else '')]+=1;x=(id,e[:4])
print('records that differ from the old file before the change',dict(bad),x if bad else '')
z=lambda d,i:d.loc[i] if i in d.index else pd.Series(0.,index=Y.columns)
for id,o in S0.iterrows():
    if not fb[id]:put(id,o,z(dA,id))
for id,o in L0.iterrows():
    if id in I:put(id,o,z(dL,id))
for a,o in DS.iterrows():put('d-'+a,o,z(dD,a))
for a,o in SG.iterrows():put('s-'+a,o,z(dS,a))
put('in',IN,dI)
# Bhadrachalam town (50,087 people): from Andhra Pradesh's seat and district to Telangana's
t=X.loc['579086'];ADD='p hh f m6 f6 sc st ml fl wm wf mw cl al hi'.split()
for a,b in(('ap-53','ts-119'),('ap-ls-1','ts-ls-16'),('d-ap-alluri-sitharama-raju','d-ts-bhadradri-kothagudem')):
    for k in ADD:V[k][I[a]]-=int(t[k]);V[k][I[b]]+=int(t[k])
    V['up'][I[a]]-=int(t.p);V['up'][I[b]]+=int(t.p);V['nt'][I[a]]-=1;V['nt'][I[b]]+=1
i=I['s-ap'];j=I['s-ts'];V['up'][i]-=int(t.p);V['up'][j]+=int(t.p);V['nt'][i]-=1;V['nt'][j]+=1
for id in('ap-53','ts-119','ap-ls-1','ts-ls-16','d-ap-alluri-sitharama-raju','d-ts-bhadradri-kothagudem','s-ap','s-ts','s-kl','s-wb','in'):print(id,{k:(OLD[k][I[id]],V[k][I[id]]) for k in('p','up','nt','nv','rp','_pri','_tap','_pow','pw')})
print({a[2:]:round(100*V['up'][I[a]]/V['p'][I[a]],2) for a in I if a[:2]=='s-'},round(100*V['up'][I['in']]/V['p'][I['in']],2))
pk.save(B+'au/cen_a.json',c);pickle.dump(set(X.index[ct]),open(B+'au/ct.pkl','wb'))
