# data/rel.json: religion by the census's districts (exact counts), and the districts in which the people of each seat live
import csv,json,sys,pickle,collections as C,pandas as pd
B='./';sys.path.insert(0,B);import pk
R=list(csv.DictReader(open(B+'dl17/nishusharma1608_India-Census-2011-Analysis_master_india-districts-census-2011.csv',encoding='utf8')))
K=['Hindus','Muslims','Christians','Sikhs','Buddhists','Jains','Others_Religions','Religion_Not_Stated']
v=[[int(r[k]) for k in K] for r in R];nam=lambda i,x:('Leh' if i==3 else ' '.join(x.replace(' AND ',' and ').split())+(' Delhi' if 90<=i<=98 and 'Delhi' not in x else ''));n=[nam(i+1,r['District name'].strip()) for i,r in enumerate(R)];assert [int(r['District code']) for r in R]==list(range(1,641))
AC,X,T,FL=pickle.load(open(B+'out12/ac_m.pkl','rb'));X=X[~X.index.duplicated()];m=pickle.load(open(B+'out12/ac2pc_m.pkl','rb'))
q=pd.read_parquet(B+'shrug/pca.parquet',columns=['shrid2']).shrid2;D=pd.Series(q.str[6:9].astype(int).values,index=q.str[-6:].values);D=D[~D.index.duplicated()]
W_=pickle.load(open(B+'au/twdir.pkl','rb'))['d'];W_=W_[(W_.sd!='00000')&(W_.d!='000')];E_=pd.Series(W_.d.astype(int).values,index=W_.c.values);E_=E_[~E_.index.duplicated()];both=D.index.intersection(E_.index);print('two lists agree on the district',int((D[both]==E_[both]).sum()),'of',len(both));D=pd.concat([D,E_[~E_.index.isin(D.index)]]);t=T.copy();t['p']=X.p.reindex(t.q).values*t.w.values;t['c']=D.reindex(t.q).values;t['c']=t.c.fillna(0).astype(int);t.loc[t.q=='579086','i']='ts-119'
print('places without a 2011 district',int((t.c==0).sum()),int(t.p[t.c==0].sum()));t=t[(t.c>0)&(t.p>0)]
def sh(g):
    s=g.groupby('c').p.sum().sort_values(ascending=False);a=s/s.sum()*100;return[z for c,x in a.items() if x>=3 for z in(int(c),int(round(x)))][:8]
s={i:sh(g) for i,g in t.groupby('i')};L=t.assign(l=t.i.map(m)).dropna(subset=['l']);s.update({i:sh(g) for i,g in L.groupby('l')})
for i,c in(('ch-ls-1',[55,100]),('ld-ls-1',[587,100]),('dn-ls-2',[496,100])):s[i]=c
pp=lambda c:sum(v[c-1]);mix=lambda *c:[z for x in sorted(c,key=lambda x:-pp(x)) for z in(x,round(100*pp(x)/sum(map(pp,c))))]
s['dn-ls-1']=mix(494,495);s['an-ls-1']=mix(638,639,640);s['la-ls-1']=mix(3,4)
ids=[g['properties']['i'] for o in('ac','pc') for g in json.load(open(B+'bh/data/seats.json'))['objects'][o]['geometries'] if g.get('properties') and g['properties'].get('i')]
print('seats',len(ids),'with districts',sum(i in s for i in ids),[i for i in ids if i not in s][:40]);print(C.Counter(len(x)//2 for x in s.values()))
S={}
CODE=dict(zip(range(1,36),'jk hp pb ch uk hr dl rj up br sk ar nl mn mz tr ml as wb jh od cg mp gj dn dn mh ap ka ga ld kl tn py an'.split()))
P=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id').pc11_state_id
for c in range(1,641):
    a=CODE[int(P[c])];a='la' if c in(3,4) else 'ts' if 532<=c<=541 else a;S[a]=[x+y for x,y in zip(S.get(a,[0]*8),v[c-1])]
S['in']=[sum(z) for z in zip(*v)];print({a:[round(100*x/sum(z),1) for x in z[:4]] for a,z in S.items()})
print(s.get('up-52'),s.get('up-ls-3'),s.get('ts-119'),s.get('mh-182'),[n[c-1] for c in s['up-52'][::2]])
pk.save(B+'au/rel.json',{'n':n,'v':v,'t':S,'s':s});import os;print(os.path.getsize(B+'au/rel.json'))
