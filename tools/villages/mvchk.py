# which moves are certain (2011 district), which need a second look
import pickle,pandas as pd,numpy as np,collections,json
B='./'
W=pd.read_pickle(B+'out12/w1s.pkl');W['tv']=W.tv.astype(str) if 'tv' in W else W.index.astype(str);W=W.drop_duplicates('tv').set_index('tv');print(list(W.columns))
MV=pickle.load(open(B+'out12/moves.pkl','rb'));K0=pickle.load(open(B+'out/key.pkl','rb'));D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');kp=D.kp.fillna(0)
W['D']=W.pc11_d_id.astype(str) if 'pc11_d_id' in W else W.D.astype(str)
d11=W.D.to_dict();par={}
for s,(tv,_) in K0.items():
    c=collections.Counter(d11.get(q) for q in tv if q in d11 and d11[q] not in('000','nan'));par[s]=c.most_common(1)[0][0] if c else None
kids=collections.defaultdict(list)
for s,d in par.items():kids[d].append(s)
R=[]
for q,a,b in MV:
    d=d11.get(q);x='i' if par[a]!=d and par[b]==d else 'ii' if par[a]==d and par[b]==d else 'iii' if par[a]==d else 'iv';R.append((q,a,b,d,x,int(kp.get(q,0))))
R=pd.DataFrame(R,columns='tv a b d c pop'.split());print(R.c.value_counts().to_dict());R.to_pickle(B+'out12/mvc.pkl')
J=pd.read_pickle(B+'out12/jjm.pkl').set_index('s');rp=kp.copy();rp[rp.index>='800000']=0
m=(J.old/J.hh).groupby(J.st).median()
def gain(a,b,p):  # nearer to the ministry's household list if this group moves?
    z=[]
    for s,k in((a,-1),(b,1)):
        if s not in J.index:z.append(None);continue
        o=J.old[s];h=J.hh[s]*m[s[:2]];z.append((round(float(np.log(max(o,1)/h)),2),round(float(np.log(max(o+k*p,1)/h)),2)))
    return z
for c in('i','ii','iii','iv'):
    g=R[R.c==c].groupby(['a','b']).agg(n=('tv','size'),pop=('pop','sum')).reset_index();g['rp']=[int(rp.reindex(R[(R.a==a)&(R.b==b)&(R.c==c)].tv).fillna(0).sum()) for a,b in zip(g.a,g.b)];g=g.sort_values('pop',ascending=False);print('====',c,len(g),'pairs',g.n.sum(),'places',g['pop'].sum())
    for r in g.head({'i':25,'ii':75,'iii':70,'iv':25}[c]).itertuples():
        if r.n>=6 or r.pop>15000:print(f'{r.a:32s}{r.b:32s}{r.n:4d} {r.pop:8d}',*gain(r.a,r.b,r.rp))
