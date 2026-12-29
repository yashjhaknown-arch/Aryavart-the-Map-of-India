# party results by state and election: seats won (from the checked seat results), votes of every candidate added up -> trend.pkl
import pandas as pd,numpy as np,pickle,collections,re,json
D='../dl/sameerumralkar__india-lok-sabha-results/data/'
A=pd.read_csv(D+'ae_candidates.csv.gz',low_memory=False,usecols=['year','state','ac_no','party','votes','sex','won']);G=pd.read_csv(D+'candidates.csv',low_memory=False);print(list(G.columns));print(G.head(1).T.to_string()[:500]);print(sorted(G.year.unique()) if 'year' in G else '')
print(A.groupby('year').votes.sum().tail(3));print(A.sex.value_counts(dropna=False).to_dict())
c=pickle.load(open('../out12/con12.pkl','rb'))
W=collections.Counter((x['st'].replace('_',' '),x['y'],q[1]) for x in c if not x['by'] for q in x['c'][:x['s']])
V=collections.Counter()
for x in c:
    if not x['by']:V[x['st'].replace('_',' '),x['y']]+=max(0,x['vv'])
a=A.groupby(['state','year']).votes.sum();print(sorted(set(A.state)-{k[0] for k in V}),sorted({k[0] for k in V}-set(A.state)))
R=[(k,V[k],a.get(k,0),a.get(k,0)/v if v else 0) for k,v in V.items()];b=[r for r in R if abs(r[3]-1)>.02];print(len(R),'elections;',len(b),'differ >2%');print(sorted(b,key=lambda r:-abs(r[3]-1))[:40])
pickle.dump((A,G),open('cands.pkl','wb'))
