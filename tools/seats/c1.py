# step 1 for the Lok Sabha: seats, numbers, names, union territories and the assembly seats in each -> out/p1.pkl
import sys,json,pickle,re,collections,numpy as np,pandas as pd,shapely,shapefile,csv
from shapely.geometry import shape,mapping
B=sys.argv[1];D=B+'/dl/'
f=[x for x in json.load(open(D+'rel/pc2024.geojson'))['features'] if x['properties']['is_constituency']]
S,seats=pickle.load(open(B+'/out/s3.pkl','rb'))
UT={'U01':('an','Andaman & Nicobar'),'U02':('ch','Chandigarh'),'U03':('dn','Dadra & Nagar Haveli and Daman & Diu'),'U06':('ld','Lakshadweep'),'U09':('la','Ladakh')}
sc={}; inv={v:k for k,v in S.items()}
for x in f:
  q=x['properties'];sc[q['state_ut_code']]=UT[q['state_ut_code']][0] if q['state_ut_code'] in UT else inv[q['state_ut_name']]
G=np.array([shape(q['geometry']).buffer(0) for q in f],object);meta=[(sc[q['properties']['state_ut_code']],int(q['properties']['ls_seat_code']),q['properties']['ls_seat_name']) for q in f]
ty={}
for q in pd.read_csv(D+'in-rolls__eci_results/data/release/GE_2024.csv.gz',low_memory=False).drop_duplicates(['State_Name','Constituency_No']).itertuples(): ty[(q.State_Name.replace('_',' '),int(q.Constituency_No))]=(q.Constituency_Type,q.Constituency_Name)
byst=collections.defaultdict(list);[byst[m[0]].append(j) for j,m in enumerate(meta)];low=[];mem=collections.defaultdict(list)
for x in seats:
  J=byst[x['st']];a=shapely.area(shapely.intersection(x['g'],G[J]));k=int(a.argmax())
  if a[k]==0: k=int(shapely.distance(x['g'].representative_point(),G[J]).argmin())
  r=a[k]/x['g'].area;x['pc']=meta[J[k]][1];mem[J[k]].append(x)
  if r<.75: low.append((x['st'],x['no'],x['name'],round(float(r),2),meta[J[k]][2]))
import difflib
nk=lambda s:re.sub('[^A-Z]','',re.sub(r'\(.*?\)','',str(s).upper()));sm=lambda a,b:difflib.SequenceMatcher(None,nk(a),nk(b)).ratio()
cs=pd.read_csv(D+'skthewimp__india-constituency-maps/mappings/ac_pc_post2008.csv');codes={v:k for k,v in sc.items()};M={}
for q in cs.itertuples():
  st,n=sc.get(q.st_code),int(q.ac_no)
  if q.st_code=='S01': st,n=('ts',n) if n<=119 else ('ap',n-119)
  if st: M[(st,n)]=(q.ac_name,q.pc_name)
mv=0;mem=collections.defaultdict(list);nomap=0
for x in seats:
  J=byst[x['st']];j=next(j for j in J if meta[j][1]==x['pc']);v=M.get((x['st'],x['no']))
  if v and x['st'] not in('as','jk') and sm(v[0],x['name'])>.5:
    k=max(J,key=lambda k:sm(v[1],meta[k][2]))
    if sm(v[1],meta[k][2])>.75 and k!=j and (x['st'],x['no']) not in {('gj',2),('gj',38),('gj',74),('gj',89),('gj',99),('tn',223),('tr',29)}: mv+=1;print('moved',x['st'],x['no'],x['name'],meta[j][2],'->',meta[k][2]);j=k
  else: nomap+=1
  FX={('pb',107):12,('pb',108):12,('jk',27):1,('rj',65):8,('rj',66):8,('rj',67):8,('rj',68):8,('up',24):5,('od',111):18}.get((x['st'],x['no']))
  if FX: j=next(k for k in J if meta[k][1]==FX)
  x['pc']=meta[j][1];mem[j].append(x)
print('moved',mv,'no csv',nomap)
print('weak',len(low),low);c=collections.defaultdict(collections.Counter)
for j,m in enumerate(meta): c[m[0]][len(mem[j])]+=1
print({k:dict(v) for k,v in c.items()})
d=pd.read_csv(B+'/out/dist2011.csv');dc=lambda *n:d[d['District code'].isin(n)]
print(d[d['State name'].str.contains('ANDAMAN|CHANDIGARH|LAKSH|DAMAN|NAGAR')|d['District name'].isin(['Leh','Kargil','Leh(Ladakh)'])][['District code','State name','District name','Population']].to_string())
r=shapefile.Reader(D+'skthewimp__india-constituency-maps/pre2008/parliamentary/india_parliamentary.shp',encoding='latin1');og=[];rec=[]
for q in r.iterShapeRecords(): og.append(shape(q.shape).buffer(0));rec.append(q.record)
og=np.array(og,object);P=[]
for j,m in enumerate(meta):
  g=G[j];a=shapely.area(shapely.intersection(g,og))/g.area
  p=sorted([(round(float(a[k]),3),rec[k].ST_CODE,int(rec[k].PC_NO),rec[k].PC_NAME) for k in np.where(a>.05)[0]],reverse=True)
  full=[n for n in (S.get(m[0]) or {'an':'Andaman & Nicobar Islands','ch':'Chandigarh','dn':'Dadra & Nagar Haveli And Daman & Diu','ld':'Lakshadweep','la':'Ladakh'}[m[0]],)][0]
  P.append(dict(st=m[0],no=m[1],name=m[2],type=ty.get((full,m[1]),('?',''))[0],eci=ty.get((full,m[1]),('?',''))[1],g=g.simplify(.003),pre=p,mem=[(x['no'],x['cen']) for x in mem[j]]))
print('no type',[(p['st'],p['no'],p['name']) for p in P if p['type']=='?']);print([(p['st'],p['no'],p['name'],p['eci']) for p in P if p['eci'] and re.sub('[^A-Z]','',p['name'].upper())[:4]!=re.sub('[^A-Z]','',p['eci'].upper())[:4]])
pickle.dump((S,P,{(x['st'],x['no']):x['pc'] for x in seats}),open(B+'/out/p1.pkl','wb'))
