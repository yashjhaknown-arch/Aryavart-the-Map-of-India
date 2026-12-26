# the list of candidates since 1961 as one quick table -> t.pkl
import json,sys,pandas as pd,collections
b=sys.argv[1]+'/dl/'
D=b+'Divesh-Kumar-Chordia__india-delimitation-map/data/'
j=json.load(open(D+'ac_india_old.json'))['features']
t=pd.read_csv(b+'tcpd__tcpd-ld-data-archive/downloads/All_States/All_States_AE.csv.gz',low_memory=False,usecols=['State_Name','Year','DelimID','Constituency_No','Constituency_Name','Position','Poll_No','Assembly_No','Party','Votes','Margin','Electors','District_Name','Turnout_Percentage'])
t.to_pickle(b+'../t.pkl')
r=pd.read_csv(b+'in-rolls__eci_results/data/release/AE_2023_2026.csv.gz',low_memory=False)
by=collections.defaultdict(list)
for f in j: by[f['properties']['s']].append(f['properties'])
for s,l in sorted(by.items()):
  n=[p['no'] for p in l]; k=s.replace(' ','_')
  x=t[(t.State_Name.str.replace('&','&')==k)&(t.Poll_No==0)]
  y=x[x.DelimID==x.DelimID.max()] if len(x) else x
  nm=dict(zip(y[y.Year==y.Year.max()].Constituency_No,y[y.Year==y.Year.max()].Constituency_Name)) if len(y) else {}
  same=sum(1 for p in l if str(nm.get(p['no'],''))[:3].upper()==p['n'][:3].upper())
  print(s,len(l),'max',max(n),'dup',len(n)-len(set(n)),'nopop',sum(1 for p in l if not p.get('pop')),'| tcpd yrs',sorted(x.Year.unique()) if len(x) else None,'latestN',len(nm),'match3',same,'ids',l[0]['id'])
print(sorted(t.State_Name.unique()))
print(r.groupby(['State_Name','Year']).Constituency_No.nunique())
print(json.load(open(D+'states.json')) if 0 else str(json.load(open(D+'states.json')))[:600])
w=t[(t.Position==1)]; print('winner null margin',w.Margin.isna().sum(),'null district',w.District_Name.isna().mean(), t.groupby('DelimID').Year.agg(['min','max']))
