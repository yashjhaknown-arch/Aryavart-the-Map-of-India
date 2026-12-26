# city ward shapes + ward winners -> out/w3.pkl {tv: dict(n,L=[[no,name,geom]],win={no:[name,party,votes]},wy)}
import sys,pandas as pd,re,shapely,collections,pickle,numpy as np
B=sys.argv[1];sys.path.insert(0,B);import ro,v1
R=ro.Ro();R.D=pickle.load(open(B+'/out/rod.pkl','rb'));R.dev=v1.rom;D=B+'/dl/'
w=pd.read_parquet(D+'wards/w.parquet');co=lambda *c:w[list(c)].astype(object).bfill(axis=1).iloc[:,0]
w['t']=co('TownName','town_name','townname_1');w['tc']=co('TownCensusCode2011','town_census_code_2011','towncensuscode2011_1','towncensuscode');w['s']=co('State','state_1')
w['wn']=co('Ward_LGD_Name','ward_lgd_name_1','wardlgdname','wardname','ward_name__source_','standwardname','sourcewardname_1','lgd_name','ward_name');w['wc']=co('SourceWardCode','sourcewardcode_1','wardcode','ward_code__source_','ward_code')
def num(c,n):
  for x in(c,n):
    if isinstance(x,str) or x==x and x is not None:
      m=re.search(r'\d+',re.sub(r'\.0$','',str(x)).split('NO')[-1] if x is n else re.sub(r'\.0$','',str(x)))
      if m: return int(m[0])
  return None
w['no']=[num(c,n) for c,n in zip(w.wc,w.wn)];g=shapely.make_valid(shapely.from_wkb(w.geometry.values));w['g']=g
M=pd.read_pickle(B+'/out/w1.pkl');T=M[M.tv>='800000'].reset_index(drop=True);tr=shapely.STRtree(T.g.values);p=shapely.point_on_surface(g);a,b=tr.query(p,predicate='intersects');hit=dict(zip(a,b))
w['tv']=[T.tv[hit[i]] if i in hit else None for i in range(len(w))];w['grp']=w.t.fillna('?').astype(str)+'|'+w.s.fillna('?').astype(str)
O={}
nm=lambda s:re.sub(r'\s+',' ',str(s)).strip()
for k,q in w.groupby('grp'):
  c=q.tc.dropna().astype(str).str.split('.').str[0];v=q.tv.dropna().value_counts();tv=v.index[0] if len(v) else (c.iloc[0].zfill(6) if len(c) and (T.tv==c.iloc[0].zfill(6)).any() else None)
  if tv is None: print('no town',k,len(q));continue
  L=[]
  for r in q.itertuples():
    n=nm(r.wn) if isinstance(r.wn,str) else '';n='' if re.search(r'(?i)null|ward\s*(no|number)?[\s.\-]*\d',n) or not re.search('[A-Za-z]{3}',n) else R(n)
    L.append([r.no,n,r.g])
  if k.startswith('?'): print('unnamed',k,len(q),T.tv_name[T.tv==tv].tolist())
  O.setdefault(tv,[]).append((k,L))
Z={}
for tv,A in O.items():
  A.sort(key=lambda a:-len(a[1]));k,L=A[0];n=k.split('|')[0];Z[tv]=dict(n=T.tv_name[T.tv==tv].iloc[0] if n=='?' else n,L=L)
def P(s):
  s=str(s or '').strip();u=s.upper().replace('.','')
  for a,b in(('REVOLUTIONARY SOC','RSP'),('ALL INDIA FORWARD|FORWARD BLOC','AIFB'),('BHARATIYA JANATA|^BJP|भाजपा','BJP'),('UDDHAV|UBT','SHSUBT'),('SHARAD','NCPSP'),('NATIONALIST CONGRESS|^NCP','NCP'),('SHIV ?SENA|^SS$|^SHS','SHS'),('TRINAMOOL|AITC|^TMC','AITC'),('CONGRESS|^INC|कांग्रेस|காங்','INC'),('AAM AADMI|^AAP|आप','AAAP'),('AIMIM|MAJLIS|^MIM','AIMIM'),('BIJU JANATA|^BJD','BJD'),('^TRS|TELANGANA RASH','TRS'),('NAVNIRMAN|^MNS','MNS'),('BAHUJAN SAMAJ|^BSP|बसपा','BSP'),('SAMAJWADI|^SP$|सपा','SP'),('MARXIST|^CPI ?\\(?M','CPM'),('COMMUNIST|^CPI','CPI'),('INDEPEND|^IND|निर्दलीय|சுயே','IND'),('AKALI|^SAD','SAD')):
    if re.search(a,u): return b
  t=s.replace(' ','').rstrip('.')
  return {'தி.மு.க':'DMK','அ.இ.அ.தி.மு.க':'ADMK','அ.தி.மு.க':'ADMK','பா.ஜ.க':'BJP','ம.தி.மு.க':'MDMK','வி.சி.க':'VCK','சி.பி.எம்':'CPM','இ.தே.கா':'INC','சி.பி.ஐ(எம்)':'CPM','சி.பி.ஐ':'CPI','பி.ஜே.பி':'BJP','இ.யூ.மு.லீ':'IUML','அ.ம.மு.க':'AMMK','எஸ்.டி.பி.ஐ':'SDPI','பா.ம.க':'PMK'}.get(t,'' if ro.na.search(s) else s[:18])
iv=lambda v:0 if pd.isna(v) or str(v)=='' else int(float(str(v).replace(',','')))
E=D+'in-rolls__local_elections';W=[]
def add(tab,body,y,no,win,par,vo): 
  for r in tab.to_dict('records'):
    if win is None or isinstance(r.get(win),str): W.append((re.sub('\\s+',' ',str(r[body] if body in r else body)),y if isinstance(y,int) else int(r[y]),re.sub(r'\.0$','',str(r[no])),R(r[win]) if win else '',P(r.get(par)),iv(r.get(vo)) if vo else 0))
d=pd.read_csv(E+'_maharashtra/data/maharashtra/release/mumbai/bmc_winners_2026.csv');add(d,'Greater Mumbai',2026,'ward_no','winner','party','votes')
d=pd.read_parquet(E+'_tamil_nadu/data/release/urban/winners.parquet');print('tn',d[d.year.astype(int)==2022].party.value_counts().head(14).to_dict());add(d[d.year.astype(int)==2022],'body','year','ward_no','winner','party','votes')
d=pd.read_parquet(E+'_telangana/data/release/urban/ghmc/winners.parquet');add(d[d.year.astype(int)==2020],'body','year','ward_no','winner','party',None)
d=pd.read_parquet(E+'/data/west_bengal/release/kolkata/2015/winners.parquet');add(d,'Kolkata',2015,'ward_no','winner_name_raw','party_raw',None)
d=pd.read_parquet(E+'/data/chandigarh/release/winners.parquet');add(d[d.election_year.astype(int)==2021],'Chandigarh',2021,'ward_no','winner_name','party','winner_votes')
d=pd.read_parquet(E+'_odisha/data/release/urban/winners.parquet');add(d[d.year.astype(int)==2022],'body','year','ward_no','winner','winner_party',None)
d=pd.read_parquet(E+'/data/madhya_pradesh/release/urban/winners.parquet');add(d,'body','year','ward_no','winner','party',None)
d=pd.read_parquet(E+'/data/delhi/release/winners.parquet');d=d[d.year.astype(int)==2022];print('delhi',{k:str(v)[:20] for k,v in d.iloc[5].items() if v==v})
wn=[c for c in('winner_name','winner','candidate_name','name') if c in d];add(d,'Delhi',2022,'ward_number',wn[0] if wn else None,'winner_party',None)
G=collections.defaultdict(dict)
for b,y,no,a,p,v in W:
  m=re.search(r'\d+',no)
  if m: G[(b,y)][int(m[0])]=[a,p,v]
print({k:(len(v),collections.Counter(x[1] for x in v.values()).most_common(4)) for k,v in G.items()})
from rapidfuzz import fuzz
for tv,z in Z.items(): z['nos']=len({l[0] for l in z['L'] if l[0]})
for (b,y),v in G.items():
  c=[(tv,z['n'],len(z['L']),z['nos']) for tv,z in Z.items() if fuzz.partial_ratio(re.sub('greater |municipal.*','',b.lower()).strip(),z['n'].lower())>=85];print(b,y,len(v),'shapes:',c)
print('cities',len(Z),'wards',sum(len(z['L']) for z in Z.values()),sorted([(z['n'],len(z['L']),z['nos']) for z in Z.values()],key=lambda x:-x[1])[:150])
pickle.dump((Z,dict(G)),open(B+'/out/w3.pkl','wb'))
