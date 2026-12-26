# step 4: contests 1952-2026 -> one tidy table, then link to current seats
import pickle,sys,json,re,difflib,time,collections,numpy as np,pandas as pd
from multiprocessing import Pool
B=sys.argv[1];D=B+'/dl/';T=time.time()
def N(s):
  s=re.sub(r'\([^)]*\)?','',str(s).upper()); s=re.sub(r'\b(SC|ST|GEN)\b','',s); return re.sub(r'[^A-Z0-9]','',s)
sim=lambda a,b:difflib.SequenceMatcher(None,a,b).ratio()
def tc(s):
  s=re.sub(r'\s+',' ',str(s).strip()); return ' '.join(w if re.fullmatch(r'(I{1,3}|IV|VI{0,3}|IX)',w) else w[:1].upper()+w[1:].lower() for w in s.replace('.','. ').split()) if s!='nan' else ''
cn=lambda s:re.sub(r'(?<=[\s\-(])[a-z]',lambda m:m[0].upper(),re.sub(r'\s*\((SC|ST|GEN)\)?','',re.sub(r'\s+',' ',str(s).strip()),flags=re.I).title().replace("'S","'s")).strip()
SPLIT=dict(ap=['Madras'],ts=['Andhra_Pradesh','Hyderabad'],mh=['Bombay','Madhya_Pradesh','Hyderabad'],gj=['Bombay','Sourastra','Kutch'],ka=['Mysore','Bombay','Hyderabad','Madras','Coorg'],kl=['Travancore_Cochin','Madras'],tn=['Madras','Travancore_Cochin'],mp=['Madhya_Bharat','Bhopal','Vindhya_Pradesh','Rajasthan'],cg=['Madhya_Pradesh'],rj=['Ajmer','Bombay','Madhya_Bharat'],pb=['PEPSU'],hr=['Punjab','PEPSU'],hp=['Punjab','Bilaspur'],uk=['Uttar_Pradesh'],jh=['Bihar'],ml=['Assam'],nl=['Assam'],mz=['Assam'],ar=['Assam'],wb=['Bihar'],ga=['Goa_Daman_&_Diu'],dn=['Dadra_&_Nagar_Haveli','Daman_&_Diu','Goa_Daman_&_Diu'],la=['Jammu_&_Kashmir'])
ABBR={'United Democratic Party':'UDP'}
def load():
  c=['State_Name','Assembly_No','Constituency_No','Year','month','DelimID','Poll_No','Position','Candidate','Party','Votes','Valid_Votes','Electors','Constituency_Name','Constituency_Type','N_Cand','Turnout_Percentage']
  L=[]
  for q,f in ((0,'tcpd__tcpd-ld-data-archive/downloads/All_States/All_States_GE.csv.gz'),(1,'in-rolls__eci_results/data/release/GE_2024.csv.gz'),(3,'in-rolls__eci_results/data/release/GE_byelections_2022_2026.csv.gz')):
    x=pd.read_csv(D+f,usecols=c,low_memory=False);x['q']=q;L.append(x)
  t=pd.concat(L);t['State_Name']=t.State_Name.str.replace(',','').replace({'Dadra & Nagar Haveli And Daman & Diu':'Dadra_&_Nagar_Haveli_And_Daman_&_Diu'});t=t[t.Party!='NOTA'];t['Votes']=pd.to_numeric(t.Votes,errors='coerce').fillna(0)
  t=t[t.Constituency_No.notna()&t.Year.notna()].sort_values('Votes',ascending=False,kind='stable')
  # keep file's own winner first (uncontested / withdrawn cases)
  t=t.assign(w=(t.Position!=1)).sort_values(['w','Votes'],ascending=[True,False],kind='stable')
  C={}
  nn=lambda v:None if pd.isna(v) else v
  for (st,a,y,p,n,q),g in t.groupby(['State_Name','Assembly_No','Year','Poll_No','Constituency_No','q'],sort=False,dropna=False):
    r=g.iloc[0];by=int(p>0);y=int(y);n=int(n);k=(st,y,by,n,int(a) if a==a else 0) if not by else (st,y,1,n,int(p) if q==0 else 0)
    if by and q==3 and any(kk in C for kk in [(st,y,1,n,pp) for pp in range(1,6)]): continue
    if not by and q==2 and any((st,y,0,n,aa) in C for aa in (0,k[4])): continue
    cand=[[tc(u.Candidate),str(u.Party) if u.Party==u.Party else 'IND',int(u.Votes)] for u in g.head(3).itertuples()]
    vv=nn(r.Valid_Votes);vv=int(float(vv)) if vv not in(None,'') else int(g.Votes.sum())
    C[k]=dict(st=st,y=y,m=int(r.month) if r.month==r.month else 0,by=by,no=n,dl=int(r.DelimID) if r.DelimID==r.DelimID else 0,name=cn(r.Constituency_Name),ty=str(r.Constituency_Type)[:3],s=1,c=cand,vv=vv,el=int(float(r.Electors)) if r.Electors==r.Electors else 0,to=round(float(r.Turnout_Percentage),1) if r.Turnout_Percentage==r.Turnout_Percentage else 0,n=len(g),a=k[4])
  C[('Gujarat',2024,0,24,18)]=dict(st='Gujarat',y=2024,m=4,by=0,no=24,dl=4,name='Surat',ty='GEN',s=1,c=[['Mukesh Dalal','BJP',0]],vv=0,el=0,to=0,n=1,a=18)
  for c in C.values():
    if c['y']>=2009: c['dl']=5 if c['y']>=2024 and c['st'] in('Assam','Jammu_&_Kashmir','Ladakh') else 4 if c['st'] not in('Assam','Jammu_&_Kashmir') else 3
  i=pd.read_csv(D+'tcpd__IndianElectionsDataset_1951-to-1962/TCPD_IED_1951-62.csv',encoding_errors='replace',low_memory=False)
  i=i[i.Election_Type=='GE'];i=i.assign(w=~i.Winner.astype(str).str.upper().eq('TRUE')).sort_values(['w','Votes'],ascending=[True,False],kind='stable')
  for (st,a,y,n),g in i.groupby(['State_Name','Assembly_No','Year','Constituency_No'],sort=False):
    st={'Patiala_And_East_Punjab_States_Union':'PEPSU','Orissa':'Odisha','Orrisa':'Odisha','Saurashtra':'Sourastra'}.get(st,st)
    r=g.iloc[0];s=int(r.NumberOfSeats) if r.NumberOfSeats==r.NumberOfSeats else 1
    cand=[[tc(u.Candidate),str(u.Party) if u.Party==u.Party else 'IND',int(u.Votes)] for u in g.head(s+2).itertuples()]
    e=int(r.ElectorsTotal) if r.ElectorsTotal==r.ElectorsTotal else 0;v=int(r.ElectorsWhoVoted) if r.ElectorsWhoVoted==r.ElectorsWhoVoted else 0
    C[(st,int(y),0,int(n),int(a))]=dict(st=st,y=int(y),m=0,by=0,no=int(n),dl=0,name=cn(r.Constituency_Name),ty='',s=s,c=cand,vv=int(r.VotesValid) if r.VotesValid==r.VotesValid else 0,el=e,to=round(100*v/e,1) if e and s==1 and v<=e else 0,n=len(g),a=int(a))
  return list(C.values())
def link(st):
  X=[x for x in seats if x['st']==st];cur=5 if st in('as','jk','la') else 4;own=S[st].replace(' ','_')
  P=[(x['g'].centroid.x,x['g'].centroid.y) for x in X]
  fam=[own]+SPLIT.get(st,[]);E=collections.defaultdict(list)
  for c in CON:
    if c['st'] in fam: E[(c['st'],c['y'],c['by'],c['a'] if not c['by'] else 0)].append(c)
  out=[[] for _ in X]
  prename=[];same=[]
  for x in X:
    n0=N(x['name']);pr=x['pre'];b=None
    for p in pr:
      if p[0]>=.2 and sim(N(p[3]),n0)>.85: b=p;break
    b=b or (pr[0] if pr else None);prename.append((N(b[3]),b[0],b[2]) if b else None)
  idx={x['no']:i for i,x in enumerate(X)}
  km=lambda a,b:111*np.hypot((a[0]-b[0])*.92,a[1]-b[1])
  gz=PRE  # normalized pre-2008 and current names -> locations
  for (s,y,by,a),L in E.items():
    offs=0
    if st in('ap','ts') and s=='Andhra_Pradesh' and L[0]['dl']==4:
      big=max(c['no'] for c in L)>25 or y<2014
      if st=='ts':
        if not big: continue
        L=[c for c in L if c['no']<=17]
      elif big: L=[c for c in L if c['no']>17];offs=17
    done=set()
    for c in L:
      if c['dl']==cur and (s==own or st=='ts'):
        i=idx.get(c['no']-offs)
        if i is not None and sim(N(c['name']),N(X[i]['name']))>.45: out[i].append((c,0,None));done.add(i)
    if not L or L[0]['dl']==cur and (s==own or st=='ts'): continue
    L=sorted(L,key=lambda c:c['no']);nm=[N(c['name']) for c in L];no=[c['no'] for c in L]
    anch=[gz.get(q,[]) for q in nm]
    if by: ref=GEN.get(s,{});loc=[ref.get(q) for q in nm]
    else:
      loc=[]
      for j in range(len(L)):
        pt=[v[0] for w in range(max(0,j-6),min(len(L),j+7)) if w!=j and len(anch[w])==1 for v in [anch[w]] if FAMOK(v[0],P)]
        loc.append((float(np.median([u[0] for u in pt])),float(np.median([u[1] for u in pt]))) if len(pt)>=2 else None)
    by_n=collections.defaultdict(list)
    for j,q in enumerate(nm): by_n[q].append(j)
    era3=(L[0]['dl'] in(3,4)) and y>=1974
    for i,x in enumerate(X):
      pn=prename[i];n0=N(x['name']);best=None
      tries=([(pn[0],1,pn[1])] if pn and era3 and not(st=='uk' and y<2002) else [(n0,2,None)]+([(pn[0],2,None)] if pn else []))
      for q,kind,ov in tries:
        J=by_n.get(q,[]);J=[j for j in J if (loc[j] is None and len(J)==1) or (loc[j] and km(loc[j],P[i])<(420 if kind==1 else 330))]
        if not J:
          J=[j for j in range(len(L)) if loc[j] and km(loc[j],P[i])<260 and sim(nm[j],q)>=.84]
          J=sorted(J,key=lambda j:-sim(nm[j],q))
        elif len(J)>1: J=sorted(J,key=lambda j:km(loc[j],P[i]) if loc[j] else 1e9)
        if J: best=(L[J[0]],kind,ov);break
      if best: out[i].append(best)
  for i in range(len(X)):
    seen={}
    for o in sorted(out[i],key=lambda o:o[1]): seen.setdefault((o[0]['y'],o[0]['by'],o[0]['a'] if not o[0]['by'] else o[0]['m']),o)
    out[i]=sorted(seen.values(),key=lambda o:(o[0]['y'],o[0]['by'],o[0]['m'],o[0]['a']))
  return st,[(x['no'],o,(prename[i] and [p for p in x['pre'] if N(p[3])==prename[i][0]][0])) for i,(x,o) in enumerate(zip(X,out))]
def FAMOK(v,P,_c={}):
  k=id(P)
  if k not in _c: a=np.array(P);_c[k]=(a.min(0)-1,a.max(0)+1)
  lo,hi=_c[k];return lo[0]<=v[0]<=hi[0] and lo[1]<=v[1]<=hi[1]
if __name__=='__main__':
  S,seats,_=pickle.load(open(B+'/out/p1.pkl','rb'));S.update(an='Andaman & Nicobar Islands',ch='Chandigarh',dn='Dadra & Nagar Haveli And Daman & Diu',ld='Lakshadweep',la='Ladakh')
  try: CON=pickle.load(open(B+'/out/conp.pkl','rb'))
  except Exception: CON=load();pickle.dump(CON,open(B+'/out/conp.pkl','wb'))
  print('contests',len(CON),time.time()-T)
  import shapefile;from shapely.geometry import shape
  PRE=collections.defaultdict(list)
  r=shapefile.Reader(D+'skthewimp__india-constituency-maps/pre2008/parliamentary/india_parliamentary.shp',encoding='latin1')
  for x in r.iterShapeRecords():
    b=x.shape.bbox;PRE[N(x.record['PC_NAME'])].append(((b[0]+b[2])/2,(b[1]+b[3])/2))
  for x in seats:
    c=x['g'].centroid;q=N(x['name'])
    if not PRE[q]: PRE[q].append((c.x,c.y))
  PRE={k:v for k,v in PRE.items() if v}
  GEN={}
  for c in CON:
    if len(PRE.get(N(c['name']),[]))==1: GEN.setdefault(c['st'],{})[N(c['name'])]=PRE[N(c['name'])][0]
  with Pool() as p: R=dict(p.map(link,sorted(S),chunksize=1))
  D3=lambda q,k:[(c,0,None) for c in sorted(CON,key=lambda c:(c['y'],c['by'])) if ('Dadra' in c['st'] or c['st'] in('Daman_&_Diu',)) and ('HAVELI' in N(c['name']))==k]
  R['dn']=[(v[0],D3(0,v[0]==[x for x in seats if x['st']=='dn' and 'Dadra' in x['name']][0]['no']),None) for v in R['dn']]
  pickle.dump(R,open(B+'/out/p4.pkl','wb'))
  gen=[len([1 for o in v[1] if not o[0]['by']]) for R1 in R.values() for v in R1]
  print('seats',len(gen),'median general elections',np.median(gen),'min',min(gen))
  for st in sorted(S):
    q=R[st];n=len(q);f=lambda lo,hi:np.mean([any(lo<=o[0]['y']<=hi for o in v[1]) for v in q])
    print(st,n,'has 52-62 %.2f 63-73 %.2f 74-07 %.2f 08+ %.2f'%(f(1952,1962),f(1963,1973),f(1974,2007),f(2008,2026)),'gen',np.median([len([1 for o in v[1] if not o[0]['by']]) for v in q]))
  print(time.time()-T)
