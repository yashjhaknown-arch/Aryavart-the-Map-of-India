# step 1: seats, numbers, names, district, census 2011, pre-2008 predecessor
import json,sys,glob,re,pickle,difflib,time
import numpy as np,pandas as pd,shapely,shapefile
from shapely.geometry import shape
from shapely.strtree import STRtree
from scipy.optimize import linear_sum_assignment
import pyarrow.parquet as pq
T=time.time();B=sys.argv[1];D=B+'/dl/';DV=D+'Divesh-Kumar-Chordia__india-delimitation-map/data/'
S=dict(ap='Andhra Pradesh',ar='Arunachal Pradesh',br='Bihar',cg='Chhattisgarh',dl='Delhi',ga='Goa',gj='Gujarat',hr='Haryana',hp='Himachal Pradesh',jk='Jammu & Kashmir',jh='Jharkhand',ka='Karnataka',kl='Kerala',mp='Madhya Pradesh',mh='Maharashtra',mn='Manipur',ml='Meghalaya',mz='Mizoram',nl='Nagaland',od='Odisha',py='Puducherry',pb='Punjab',rj='Rajasthan',sk='Sikkim',tn='Tamil Nadu',ts='Telangana',tr='Tripura',up='Uttar Pradesh',uk='Uttarakhand',wb='West Bengal')
S['as']='Assam'
def N(s):
  s=re.sub(r'\(.*?\)?$|\(.*?\)','',str(s).upper()); s=re.sub(r'\b(SC|ST|GEN)\b','',s); return re.sub(r'[^A-Z]','',s)
sim=lambda a,b:difflib.SequenceMatcher(None,a,b).ratio()
mk=lambda g:shapely.make_valid(shapely.simplify(shapely.force_2d(g),.0015))
t=pd.read_pickle(B+'/t.pkl');cols=['State_Name','Year','Constituency_No','Constituency_Name','Constituency_Type','Poll_No','Position']
t=pd.read_csv(D+'tcpd__tcpd-ld-data-archive/downloads/All_States/All_States_AE.csv.gz',usecols=cols,low_memory=False)
r=pd.read_csv(D+'in-rolls__eci_results/data/release/AE_2023_2026.csv.gz',usecols=cols,low_memory=False)
adj=pd.read_csv(D+'in-rolls__eci_results/data/release/AE_adjourned_2016_2023.csv.gz',usecols=cols)
def one(cs):
  c,s=cs;seats=[]
  k=s.replace(' ','_')
  roster={}
  for d in (t,adj,r):
    x=d[(d.State_Name==k)&(d.Poll_No==0)&(d.Position==1)&(d.Year>=2013)].sort_values('Year')
    if c=='jk' or c=='as': x=x[x.Year>=2024]
    for a in x.itertuples(): roster[int(a.Constituency_No)]=(str(a.Constituency_Name),str(a.Constituency_Type))
  F=[]
  if c=='as':
    for f in json.load(open(D+'rel/assam.geojson'))['features']: F.append((int(f['properties']['AC_NO']),f['properties']['AC_NAME'],shape(f['geometry'])))
  else:
    for p in glob.glob(f'{D}Marma-Fintech-Organization__india-electoral-boundaries/data/states/{c}/ac/*.geojson'):
      f=json.load(open(p));F.append((f['properties']['acNo'],f['properties']['acName'],shape(f['geometry'])))
  F.sort(key=lambda x:x[0]); G=[mk(f[2]) for f in F]
  old=[]
  if c not in('as','jk'):
    old=[f for f in json.load(open(DV+'ac_india_old.json'))['features'] if f['properties']['s']==s] if 0 else json.load(open(DV+'st/'+s.lower().replace(' & ','-').replace(' ','-')+'.json'))['acOld']
  og=[shapely.make_valid(shape(f['geometry'])) for f in old]; iou=np.zeros((len(F),max(1,len(og))))
  if og:
    tr=STRtree(og);q=tr.query(G,predicate='intersects')
    A=shapely.area(shapely.intersection(np.array(G,object)[q[0]],np.array(og,object)[q[1]]));ga=shapely.area(G);oa=shapely.area(og)
    iou[q[0],q[1]]=A/(ga[q[0]]+oa[q[1]]-A)
  # numbering: names vs ECI roster, helped by own number and by polygon match
  nos=sorted(roster);M=np.zeros((len(F),len(nos)))
  RN=[N(roster[n][0]) for n in nos]
  off=119 if c=='ap' else 0
  for i,(no,nm,_) in enumerate(F):
    a=N(nm);j=int(iou[i].argmax());dn=old[j]['properties']['no']-off if og and iou[i,j]>.5 and c!='gj' else None
    for m,n in enumerate(nos): M[i,m]=sim(a,RN[m])+(.12 if n==no else 0)+((3 if c=='up' else .35)*iou[i,j] if n==dn else 0)
  ri,ci=linear_sum_assignment(-M); bad=[]
  for i,m in zip(ri,ci):
    n=nos[m];no,nm,_=F[i];j=int(iou[i].argmax())
    sc=sim(N(nm),RN[m])
    if sc<.6 and not(og and sim(N(old[j]['properties']['n']),RN[m])>.6): bad.append((no,nm,n,roster[n][0]))
    cen=None
    if og and c!='gj' and iou[i,j]<.7:   # same number and name: the profile is keyed to that seat
      js=[q for q,o in enumerate(old) if o['properties']['no']-off==n and sim(N(o['properties']['n']),RN[m])>.6 and iou[i,q]>.25]
      if js: j=js[0]
    if og and (iou[i,j]>=.7 or (c!='gj' and old[j]['properties']['no']-off==n and iou[i,j]>.25)): cen={x:old[j]['properties'][x] for x in('pop','sc','st','lit','sr','urb','rel')}
    seats.append(dict(st=c,no=n,name=roster[n][0],type=roster[n][1],g=G[i],full=F[i][2],cen=cen,iou=float(iou[i,j]),oldname=old[j]['properties']['n'] if og else None,oldno=old[j]['properties']['no']-off if og else None))
  print(c,len(F),'roster',len(nos),'direct census',sum(1 for x in seats if x['st']==c and x['cen']),'weak names',bad[:5],flush=True)
  return seats
from multiprocessing import Pool
with Pool() as p: seats=sum(p.map(one,sorted(S.items()),chunksize=1),[])
print('t',time.time()-T,len(seats))
pickle.dump((S,seats),open(B+'/out/s1.pkl','wb'))
