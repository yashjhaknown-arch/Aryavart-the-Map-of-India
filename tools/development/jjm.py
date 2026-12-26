# independent check: rural households by district (Jal Jeevan Mission, December 2026) against the villages we count to it
import pickle,pandas as pd,numpy as np,json,collections,sys
B='./'
D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv')
K0=pickle.load(open(B+'out/key.pkl','rb'));K=pickle.load(open(B+(sys.argv[1] if len(sys.argv)>1 else 'out/key13.pkl'),'rb'));X=pd.read_pickle(B+'out/s11.pkl');print(list(X.columns)[:14]);hh=D.hh.fillna(0);hh[hh.index>='800000']=0
kp=D.kp.fillna(0);rp=kp.copy();rp[rp.index>='800000']=0
J=json.load(open('./site/data/now.json'))['tw']['v'];T={k[2:]:v[0] for k,v in J.items() if k[:2]=='d-'};print(len(T),'districts with households')
f=lambda K,s:rp.reindex(list(dict.fromkeys(K[s][0]))).fillna(0).sum()
R=pd.DataFrame([(s,T[s],f(K0,s),f(K,s)) for s in T if s in K],columns='s hh old new'.split());R['st']=R.s.str[:2];R['a']=R.old/R.hh;R['b']=R.new/R.hh;m=R.groupby('st').b.median();R['a']=np.log(R.a/R.st.map(m));R['b']=np.log(R.b/R.st.map(m));R['d']=(R.new-R.old)/np.maximum(R.old,1)
c=R[R.d.abs()>.03].copy();c['better']=c.a.abs()-c.b.abs();print('changed by more than 3 %:',len(c),'nearer to the list',(c.better>0).sum());pd.set_option('display.width',200)
print('WORSE');print(c[c.better<-.01].sort_values('better')[['s','hh','old','new','a','b','d','better']].round(3).to_string());print('BETTER');print(c[c.better>.01].sort_values('better',ascending=False)[['s','hh','old','new','a','b']].head(40).round(3).to_string())
R.to_pickle(B+'out12/jjm.pkl');z=R[R.b.abs()>.35];print('still odd',len(z));print(z.sort_values('b')[['s','hh','old','new','a','b']].round(2).to_string())
