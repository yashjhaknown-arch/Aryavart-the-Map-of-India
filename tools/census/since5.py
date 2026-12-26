# since.json: the yes-or-no answers of 2011 and 2020 compared in the same villages; places the census counted as towns (no village record) are left out
import sys,pickle,numpy as np,pandas as pd,json
B='./';sys.path.insert(0,B);import pk
F=['wf','rd','pr','bu','te','bb','cs','bk','bc','at','ne','dr','pd','po','aw','sc'];O11=['awr','bus','mob','net','ban','atm','pow']
J=pk.load(B+'bak14b/data/since.json');cen=pk.load(B+'bak14b/data/census.json');ids=J.get('i') or cen['i'];V0=J['v'];print(list(J),len(ids),list(V0)[:60])
X=pd.read_pickle(B+'out/s11.pkl');D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');D=D.reindex(X.index)
CT=pickle.load(open(B+'au/ct.pkl','rb'));ct=X.index.isin(CT|pickle.load(open(B+'au/nr.pkl','rb')));AC0,XX,T,FL=pickle.load(open(B+'out12/ac_m.pkl','rb'));m=pickle.load(open(B+'out12/ac2pc_m.pkl','rb'));K=pickle.load(open(B+'out/key13.pkl','rb'));T=T[T.q.isin(X.index)].copy()
nk=pd.Series({q:s for s,(tv,_) in K.items() for q in tv if q})
def make(ok,rp,T,nk):
    p=X.p.values.astype(float);Y=pd.DataFrame(index=X.index);z=lambda c:np.where(ok,np.nan_to_num(c),0.)
    Y['w']=z(p);Y['rp']=np.where(rp,p,0)
    for k in F:Y['f'+k]=z((X['f'+k].fillna(0)>0)*p)
    for k in O11:Y['o'+k]=z(D['_'+k].astype(float).values*p)
    AC=pd.DataFrame(Y.reindex(T.q).values*T.w.values[:,None],columns=Y.columns).groupby(T.i.values).sum();LS=AC.assign(s=[m.get(i) for i in AC.index]).dropna(subset=['s']).groupby('s').sum()
    ZZ=Y.assign(s=nk.reindex(Y.index).values).dropna(subset=['s']);DS=ZZ.groupby('s').sum();SG=ZZ.assign(s=[x[:2] for x in ZZ.s]).groupby('s').sum()
    ip=[i for i in ids if '-ls-' in i]
    for q in('ch','dn','la','ld','an'):
        k=[i for i in ip if i[:2]==q]
        if len(k)==1 and q in SG.index:LS.loc[k[0]]=SG.loc[q]
    for i,k in(('dn-ls-2',['dn-dadra-and-nagar-haveli']),('dn-ls-1',['dn-daman','dn-diu'])):LS.loc[i]=DS.reindex(k).fillna(0).sum()
    DS.index=['d-'+i for i in DS.index];SG.index=['s-'+i for i in SG.index];SG.loc['in']=Y.sum();R=pd.concat([AC,LS,DS,SG]).reindex(ids).fillna(0)
    pm=lambda a,b,lim=0:[int(round(1000*x/y)) if y>lim else -1 for x,y in zip(a,b)]
    w=np.where(R.w<.25*R.rp,0,R.w);o={'+'+k:pm(R['f'+k],w,200) for k in F};o.update({'='+k:pm(R['o'+k],w,200) for k in O11});o['cv']=pm(R.w,R.rp);return o
u=X.urb.values.astype(bool);ok=(X.hh>0).values&~u
a=make(ok,~u,T,nk);bad={k:sum(abs(x-y)>1 for x,y in zip(a[k],V0[k])) for k in a if k in V0};print('differs from the present file (records)',{k:v for k,v in bad.items() if v});print('missing',[k for k in a if k not in V0])
T2=T.copy();T2.loc[T2.q=='579086','i']='ts-119';nk2=nk.copy();nk2['579086']='ts-bhadradri-kothagudem'
b=make(ok&~ct,~u&~ct,T2,nk2);I={i:n for n,i in enumerate(ids)}
for id in('in','s-kl','s-wb','s-tn','s-up','s-mh'):print(id,{k:(V0[k][I[id]],b[k][I[id]]) for k in('=pow','+po','=awr','+rd','=bus','=ban','+bk','=net','+cs','cv') if k in V0})
for k in b:
    if k in V0:V0[k]=b[k]
print('surveyed places counted as towns',(ok&ct).sum());pk.save(B+'au/since.json',J)
