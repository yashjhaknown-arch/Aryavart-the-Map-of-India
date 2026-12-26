# Kerala ward polygons + 2025 members -> out/klw.pkl {'g':{code:[name,wards]},'t':[(district,name,wards)],'x':unplaced}; wards=[no,name,winner,party,votes,geom]
import sys,json,glob,re,pandas as pd,pickle,collections,shapely,numpy as np
from shapely.geometry import shape
from rapidfuzz import fuzz
B=sys.argv[1];sys.path.insert(0,B);import link;from ml import name
PT={'CPI(M)':'CPM','CPIM':'CPM','INDEPENDENT':'IND','Independent':'IND','KC(M)':'KCM','KEC(M)':'KCM','Kerala Congress (M)':'KCM','Kerala Congress':'KC','KC':'KC'}
T=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in re.sub(r'\s+',' ',str(s)).strip().split());k=link.k
F=[]
for f in sorted(glob.glob(B+'/dl2/klw/*.geojson')):
  for x in json.load(open(f))['features']:
    p=x['properties']
    if x['geometry'] and p['LSGD']: F.append((p['District'],p['LSGD'],p['Lsgd_Type'],p['Ward_No'],p['Ward_Name'],x['geometry']))
W=pd.DataFrame(F,columns='d l t no n g'.split());W['no']=pd.to_numeric(W.no,errors='coerce');W['t']=W.t.replace({'Grama panchayat':'Grama Panchayat','Muncipality':'Municipality'});typ=W.groupby(['d','l']).t.agg(lambda s:s.mode().iloc[0] if len(s.mode()) else None);W['t']=[typ[(a,b)] for a,b in zip(W.d,W.l)]
W['g']=shapely.make_valid(np.array([shape(g) for g in W.g],dtype=object));W['g']=[shapely.union_all([q for q in shapely.get_parts(g) if q.geom_type in('Polygon','MultiPolygon')]) for g in W.g];W['ar']=shapely.area(W.g.values);W=W[W.no.notna()].sort_values('ar').drop_duplicates(['d','l','t','no'],keep='last');W=W.sort_values(['d','l','no']).reset_index(drop=True)
print(len(W),'wards',W.groupby('t').l.nunique().to_dict(),W.d.unique())
r=pd.read_csv(B+'/dl2/kl/trend_detailed_results_2025.csv',dtype=str);r['v']=pd.to_numeric(r.Votes,errors='coerce').fillna(0).astype(int);r=r[r.LB_Type.isin(['Grama Panchayat','Municipality','Corporation'])].drop_duplicates(['LB_Code','Ward_No','Candidate_Name','Party','v']).sort_values('v',ascending=False)
tie=r.groupby(['LB_Code','Ward_No']).v.apply(lambda s:len(s)>1 and s.iloc[0]==s.iloc[1]);nc=r.groupby(['LB_Code','Ward_No']).size();w=r.drop_duplicates(['LB_Code','Ward_No']);R=collections.defaultdict(dict);L={}
second=r[r.duplicated(['LB_Code','Ward_No'])].drop_duplicates(['LB_Code','Ward_No']).set_index(['LB_Code','Ward_No']).v
for q in w.itertuples():
  key=(q.LB_Code,q.Ward_No);t=tie[key];un=nc[key]==1 and q.v==0
  if t or (q.v==0 and not un): R[q.LB_Code][int(q.Ward_No)]=('','',0,T(q.Ward_Name))
  else: R[q.LB_Code][int(q.Ward_No)]=(name(q.Candidate_Name),PT.get(q.Party,q.Party) if isinstance(q.Party,str) else 'IND',-1 if un else q.v,T(q.Ward_Name))
  L[q.LB_Code]=(q.District,q.LB_Name,q.LB_Type)
# results -> polygons by name inside district and type, then by shared ward names
pd_=collections.defaultdict(list);[pd_[(k(d)[:6],t)].append((d,l)) for (d,l),t in typ.items()];wn={a:set(k(n) for n in g.n if isinstance(n,str)) for a,g in W.groupby(['d','l'])};LK={};used=set()
for th in(100,82,0):
  for c,(d,n,t) in L.items():
    if c in LK: continue
    best=[]
    for q in pd_[(k(d)[:6],t)]+pd_[(k(d)[:6],None)]:
      if q in used: continue
      f=fuzz.ratio(k(n),k(q[1]));mine={k(x[3]) for x in R[c].values()};o=len(mine&wn[q])/max(1,len(mine))
      if (f==100 and o>.2) if th==100 else (f>=th and o>.35 if th else o>.5): best.append((o+f/200,q))
    if best: LK[c]=max(best)[1];used.add(LK[c])
print('result bodies',len(L),'joined to polygons',len(LK),[L[c] for c in L if c not in LK][:15])
inv={q:c for c,q in LK.items()};M=pd.read_pickle(B+'/out/w1.pkl');M=M[M.st=='kl'];cat=pd.read_parquet(B+'/dl/in-rolls__lgd/data/release/lgd_gram_panchayats.parquet')
U=[(d,'',l) for (d,l),t in typ.items() if t in('Grama Panchayat',None)];res,rest,dm=link.Link(B,M,cat,'kl').run(U);code={(d,l):c for (d,_,l),(c,h) in res.items()}
V=M[M.tv<'800000'];vg=shapely.make_valid(V.g.values);tr=shapely.STRtree(vg);G=dict(iter(W.groupby(['d','l'])));taken=set(code.values());rl=[]
nm=collections.defaultdict(set)
for a,b in(('gp','gp_name'),('gp2','GP_NAME')):
  for c,n in zip(V[a],V[b]):
    if isinstance(n,str): nm[c].add(k(n))
for d,_,l in rest:
  u=shapely.union_all(shapely.simplify(G[(d,l)].g.values,1e-4));ix=tr.query(u,'intersects');c=collections.Counter()
  for i in ix:
    a=shapely.area(shapely.intersection(u,vg[i]))
    for q in {V.gp.iloc[i],V.gp2.iloc[i]}:
      if q not in taken and q not in('nan','None',None): c[q]+=a
  z=sorted(((max((fuzz.ratio(k(l),h) for h in nm[q]),default=0)/100+a/u.area,q) for q,a in c.items()),reverse=True)
  if z and z[0][0]>.95: code[(d,l)]=z[0][1];taken.add(z[0][1])
  else: rl.append((d,l,[(round(s,2),sorted(nm[q])[:1]) for s,q in z[:2]]))
print('councils placed',len(code),'of',len(U),'left',len(rl),rl[:12])
O=dict(g={},t=[],x=[])
for a,g in G.items():
  c=inv.get(a);Y=R.get(c,{});P=lambda v:np.array([shapely.union_all([q for q in shapely.get_parts(z) if q.geom_type in('Polygon','MultiPolygon')]) for z in v],dtype=object);g=g.assign(g=P(shapely.make_valid(shapely.set_precision(g.g.values,1e-6))));cs=shapely.coverage_simplify(g.g.values,1.6e-4) if shapely.coverage_is_valid(g.g.values) else shapely.simplify(g.g.values,8e-5)
  WW=[]
  for q,s in zip(g.itertuples(),cs):
    y=Y.get(int(q.no),('','',0,''));WW.append([int(q.no),T(q.n) if isinstance(q.n,str) else y[3],y[0],y[1],y[2],s])
  t=typ[a]
  if a in code: O['g'][code[a]]=[T(a[1]),WW,bool(c)]
  elif t in('Municipality','Corporation'): O['t'].append((a[0],T(a[1]),WW,bool(c)))
  else:
    u=shapely.union_all(shapely.simplify(g.g.values,1e-4));tv=[V.tv.iloc[i] for i in tr.query(u,'intersects') if shapely.area(shapely.intersection(u,vg[i]))>.35*vg[i].area];O['x'].append((a[0],T(a[1]),WW,bool(c),tv,(u.centroid.x,u.centroid.y)))
pickle.dump(O,open(B+'/out/klw.pkl','wb'));A=[w for v in list(O['g'].values()) for w in v[1]];print({q:len(v) for q,v in O.items()},'wards',len(A),'with winner',sum(1 for w in A if w[2]),'pts',sum(shapely.get_num_coordinates(w[5]) for w in A),'names',[w[:5] for w in A[:6]],collections.Counter(w[3] for w in A).most_common(12))
