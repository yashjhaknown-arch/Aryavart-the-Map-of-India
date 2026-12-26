# margin of the last contest, area and history of every seat; files of the assembly seats -> data/<state>.json
import pickle,sys,json,re,collections,shapely,shapefile,pandas as pd
from shapely.geometry import mapping,shape
B=sys.argv[1];O=sys.argv[2];D=B+'/dl/'
S,seats=pickle.load(open(B+'/out/s3.pkl','rb'));R=pickle.load(open(B+'/out/s4.pkl','rb'))
tot={x['s']:x['pop'] for x in json.load(open(D+'Divesh-Kumar-Chordia__india-delimitation-map/data/states.json'))}
import importlib.util
sp=importlib.util.spec_from_file_location('b4','../tools/seats/b4.py');b4=importlib.util.module_from_spec(sp);sp.loader.exec_module(b4)
def cl(s):return b4.cn(s).replace('Cantt.','Cantt')
def P(p):
  p=p.strip();return {'United Democratic Party':'UDP','nan':'IND','Communist Party of India(Marxist)':'CPM','Tipra Motha Party':'TMP','Voice of the People Party':'VPP','ICS':'IC(S)'}.get(p,p)
AS={}
z=pd.read_csv(D+'sameerumralkar__india-lok-sabha-results/data/ae_candidates.csv.gz',low_memory=False);z=z[(z.state=='Assam')&(z.year==2006)].sort_values('votes',ascending=False)
for n,g in z.groupby('ac_no'): AS[int(n)]=[[b4.tc(u.candidate),str(u.party),int(u.votes)] for u in g.head(3).itertuples()]
fx=0
for v in R['as']:
  for o,k,ov in v[1]:
    if o['y']==2006 and not o['by'] and o['c'][0][2]!=AS[o['no']][0][2]: o['c']=AS[o['no']];o['vv']=int(z[z.ac_no==o['no']].votes.sum());fx+=1
print('assam 2006 fixed',fx)
used=collections.Counter();feats=[];rows=collections.defaultdict(list);H={(st,v[0]):v for st,L in R.items() for v in L}
avg={c:tot[S[c]]/sum(1 for x in seats if x['st']==c and x['cen']) for c in S}
for x in seats:
  st,no=x['st'],x['no'];v=H[(st,no)];c=x['cen'];E=[]
  for o,k,ov in v[1]:
    w=[[re.sub(r'\s*\((w|uncontested)\)$','',a,flags=re.I),P(p),n] for a,p,n in o['c']]
    for q in w: used[q[1]]+=1
    E.append([o['y'],o['m'],o['by'],k,o['name'] if b4.N(o['name'])!=b4.N(x['name']) else 0,o['st'].replace('_',' ') if o['st'].replace('_',' ')!=S[st] else 0,o['s'],o['vv'],o['el'],o['to'],o['n'],w])
  g=[e for e in E if not e[2]];L=E[-1];
  # margin of latest contest
  m=round(100*(L[11][0][2]-L[11][1][2])/L[7],1) if len(L[11])>1 and L[7] else 100
  p=dict(i=f'{st}-{no}',n=cl(x['name']),t=x['type'][:3].upper() if x['type'][:2] in('SC','ST') else 'GEN',d=x['dist'][0].strip(),w=L[11][0][1],y=L[0],m=m)
  if c: p.update(p=c['pop'],v=round(100*(c['pop']/avg[st]-1)),s=c['sc'],b=c['st'],l=c['lit'],u=c['urb'],x=c['sr'],r=c['rel']);
  if x.get('est'): p['e']=1
  feats.append(dict(type='Feature',properties=p,geometry=mapping(shapely.force_2d(x['full']))))
  pre=v[2];rows[st].append([no,[pre[3],round(pre[0]*100)] if pre else 0,E])
json.dump(dict(type='FeatureCollection',features=feats),open(B+'/out/ac.geojson','w'))
for st,L in rows.items():
  open(f'{O}/data/{st}.json','w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in L)+'\n]\n')
r=shapefile.Reader(D+'datameet__maps/Districts/Census_2011/2011_Dist.shp',encoding='latin1')
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(d=q.record['DISTRICT'].strip()),geometry=mapping(shape(q.shape))) for q in r.iterShapeRecords()]),open(B+'/out/dist.geojson','w'))
i=pd.read_csv(D+'tcpd__IndianElectionsDataset_1951-to-1962/TCPD_IED_1951-62.csv',encoding_errors='replace',low_memory=False)
exp=dict(zip(i.Party.astype(str),i.Party_Expanded.astype(str)))
json.dump(dict(states=[dict(c=c,n=S[c],pop=tot[S[c]],seats=sum(1 for x in seats if x['st']==c),avg=round(avg[c])) for c in sorted(S,key=S.get)]),open(B+'/out/meta.json','w'))
print(used.most_common(110));print(collections.Counter(f['properties']['w'] for f in feats).most_common(60));json.dump({k:v for k,v in exp.items() if k in used},open(B+'/out/exp.json','w'))
