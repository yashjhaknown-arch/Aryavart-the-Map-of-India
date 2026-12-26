# people counted in the atlas, grouped by the district of 2011, against the census's own district totals
import pandas as pd,pickle,json,sys,collections,numpy as np
B='./';sys.path.insert(0,B);import pk
D=pd.read_pickle(B+'out/cen.pkl');D=D if D.index.name=='tv' or 'tv' not in D else D.set_index('tv');print(D.index[:3].tolist(),D.columns.tolist()[:12],D.index.duplicated().sum())
J=pd.read_pickle(B+'out/cj.pkl');print(J.columns.tolist()[:9],J.iloc[0,:9].tolist())
d=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id').pc11_pca_tot_p
K=pickle.load(open(B+'out/key13.pkl','rb'));raw=pd.read_parquet(B+'shrug/pca.parquet',columns=['shrid2']);raw['tv']=raw.shrid2.str[-6:];dt=raw.drop_duplicates('tv').set_index('tv').shrid2.str[6:9]
c=collections.Counter(v for s,(tv,_) in K.items() for v in set(tv))
E=D[~D.index.duplicated()];tot=collections.Counter();seen=set()
kp=E.kp.to_dict();tp=E.tp.to_dict()
for s,(tv,_) in K.items():
    for v in set(tv):
        if v in seen:continue
        seen.add(v);q=dt.get(v);x=kp.get(v)
        if q is not None and x==x and x is not None:tot[q]+=x
R=[]
for k,o in d.items():
    a=tot.get(f'{k:03d}',0);R.append((k,int(o),int(a),round(100*(a-o)/o,2)))
un=[v for v in seen if v not in dt.index and (kp.get(v) or 0)>0];print('places without a 2011 district',len(un),sum(kp[v] for v in un if kp[v]==kp[v]));bad=[r for r in R if abs(r[3])>.3];print('districts',len(R),'within 0.3 %',len(R)-len(bad));nm=json.load(open(B+'out/didx.json')) if 0 else {}
print(sorted(bad,key=lambda r:-abs(r[2]-r[1]))[:40]);print('all',sum(tot.values()),d.sum())
print('-----')
c=pk.load('./site/data/census.json');I={k:i for i,k in enumerate(c['i'])};V=c['v']
W=collections.defaultdict(collections.Counter)
for s,(tv,_) in K.items():
    for v in set(tv):
        q=dt.get(v)
        if isinstance(q,str) and kp.get(v)==kp.get(v) and kp.get(v):W[s][q]+=kp[v] if v<'800000' or True else 0
back=collections.defaultdict(set)
for s,w in W.items():
    T=sum(w.values())
    for q,n in w.items():
        if n>.004*T or n>.004*d[int(q)]:back[q].add(s)
one=[(s,next(iter(w))) for s,w in W.items() if len([q for q,n in w.items() if n>.004*sum(w.values())])==1 and len(back[max(w,key=w.get)])==1]
P=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id');F=dict(p='tot_p',hh='no_hh',f='tot_f',m6='m_06',f6='f_06',sc='p_sc',st='p_st',ml='m_lit',fl='f_lit',wm='tot_work_m',wf='tot_work_f',mw='mainwork_p')
B2=[];exact=0
for s,_ in one:
    q=int(max(W[s],key=W[s].get));a=V['p'][I['d-'+s]];o=int(P.pc11_pca_tot_p[q])
    if a==o:exact+=1
    B2.append((s,a,o,round(100*(a-o)/o,2)))
print('districts unchanged since 2011:',len(one),'exact',exact,'within 0.1 %',sum(abs(b[3])<=.1 for b in B2),'within 0.5 %',sum(abs(b[3])<=.5 for b in B2));print(sorted(B2,key=lambda b:-abs(b[3]))[:45])
pickle.dump((one,{s:int(max(W[s],key=W[s].get)) for s,_ in one}),open(B+'au/one.pkl','wb'))
