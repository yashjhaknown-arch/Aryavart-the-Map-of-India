# link gram panchayat winners to village-layer GPs, per district (UP 2021/2015, Bihar 2021/2016)
import sys,re,pickle,collections,numpy as np,pandas as pd,shapely,time
from rapidfuzz import process,fuzz
from scipy.optimize import linear_sum_assignment
from multiprocessing import Pool
B=sys.argv[1];D=B+'/dl/';T=time.time()
UPD={'अमरोहा':'Amroha','अमेठी':'Amethi','अम्बेडकर नगर':'Ambedkar Nagar','अलीगढ़':'Aligarh','आगरा':'Agra','आजमगढ़':'Azamgarh','इटावा':'Etawah','उन्नाव':'Unnao','एटा':'Etah','कन्नौज':'Kannauj','कानपुर देहात':'Kanpur Dehat','कानपुर नगर':'Kanpur Nagar','कासगंज':'Kasganj','कुशीनगर':'Kushinagar','कौशाम्बी':'Kaushambi','गाजियाबाद':'Ghaziabad','गाज़ीपुर':'Ghazipur','गोंडा':'Gonda','गोरखपुर':'Gorakhpur','गौतमबुद्ध नगर':'Gautam Buddha Nagar','चन्दौली':'Chandauli','चित्रकूट':'Chitrakoot','जालौन':'Jalaun','जौनपुर':'Jaunpur','झांसी':'Jhansi','देवरिया':'Deoria','पीलीभीत':'Pilibhit','प्रतापगढ़':'Pratapgarh','प्रयागराज':'Prayagraj','फतेहपुर':'Fatehpur','फ़र्रुखाबाद':'Farrukhabad','फिरोज़ाबाद':'Firozabad','बदायूं':'Budaun','बरेली':'Bareilly','बलरामपुर':'Balrampur','बलिया':'Ballia','बस्ती':'Basti','बहराइच':'Bahraich','बांदा':'Banda','बागपत':'Baghpat','बुलंदशहर':'Bulandshahr','महराजगंज':'Mahrajganj','महोबा':'Mahoba','मीरजापुर':'Mirzapur','मुरादाबाद':'Moradabad','मेरठ':'Meerut','मैनपुरी':'Mainpuri','रामपुर':'Rampur','रायबरेली':'Rae Bareli','लखनऊ':'Lucknow','लखीमपुर खीरी':'Kheri','ललितपुर':'Lalitpur','वाराणसी':'Varanasi','शामली':'Shamli','शाहजहांपुर':'Shahjahanpur','श्रावस्ती':'Shrawasti','सन्त कबीर नगर':'Sant Kabir Nagar','सम्भल':'Sambhal','सहारनपुर':'Saharanpur','सिद्धार्थ नगर':'Siddharthnagar','सीतापुर':'Sitapur','सुलतानपुर':'Sultanpur','सोनभद्र':'Sonbhadra','हमीरपुर':'Hamirpur','हरदोई':'Hardoi','हाथरस':'Hathras','हापुड़':'Hapur','अयोध्या':'Faizabad','औरैया':'Auraiya','बाराबंकी':'Bara Banki','बिजनौर':'Bijnor','भदोही':'Bhadohi','मऊ':'Mau','मथुरा':'Mathura','मुज़फ्फरनगर':'Muzaffarnagar'}
import unicodedata
nz=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFD',str(s)).replace('\u093c','')).strip()
UPN={nz(k):v for k,v in UPD.items()}
# small deterministic Devanagari romaniser, for names without a published romanisation
CO=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',['k','kh','g','gh','n','ch','chh','j','jh','n','t','th','d','dh','n','t','th','d','dh','n','p','ph','b','bh','m','y','r','l','v','sh','sh','s','h','l']))
VO=dict(zip('अआइईउऊऋएऐओऔऑ',['a','a','i','i','u','u','ri','e','ai','o','au','o']));MA=dict(zip('ािीुूृेैोौॉ',['a','i','i','u','u','ri','e','ai','o','au','o']))
def rom(s):
  s=nz(s);o=''
  for w in s.split():
    r='';n=len(w)
    for i,c in enumerate(w):
      x=w[i+1] if i+1<n else ''
      if c in CO: r+=CO[c]+('' if x in MA or x=='्' or i==n-1 or (x in 'ंँः' and i+2>n) else 'a')
      elif c in VO: r+=VO[c]
      elif c in MA: r+=MA[c]
      elif c in 'ंँ': r+='n'
      elif c.isalnum() and c.isascii(): r+=c.lower()
    o+=r+' '
  return o.strip()
def key(s):
  s=re.sub(r'(?i)[\s\xa0]*panchayat\s*$','',str(s))
  s=re.sub(r'\(.*?\)','',str(s).lower());s=re.sub(r'[^a-z ]',' ',s)
  for a,b in(('chh','c'),('ch','c'),('sh','s'),('ph','f'),('ee','i'),('oo','u'),('aa','a'),('w','v'),('z','j'),('q','k'),('x','ks'),('au','o'),('ai','e'),('bh','b'),('dh','d'),('gh','g'),('jh','j'),('kh','k'),('th','t'),('y','i')): s=s.replace(a,b)
  s=re.sub(r'(.)\1+',r'\1',s);s=re.sub(r'\bmu\b|\bmo\b','',s);return re.sub(r'\s','',s)
sk=lambda k:re.sub(r'[aeiouhn]','',k)
def one(a):
  dn,W,G=a   # W: list of winner dicts(name latin list, block), G: list of (code,name,x,y,sub)
  if not W or not G: return dn,{}
  gk=[key(g[1]) for g in G];gs=[sk(k) for k in gk];S=np.zeros((len(W),len(G)),np.float32)
  for z in range(max(len(w['lat']) for w in W)):
    wk=[key(w['lat'][min(z,len(w['lat'])-1)]) for w in W]
    q=.65*process.cdist(wk,gk,scorer=fuzz.ratio,dtype=np.float32)+.35*process.cdist([sk(k) for k in wk],gs,scorer=fuzz.ratio,dtype=np.float32);S=np.maximum(S,q)
  xy=np.array([(g[2]*.9*111,g[3]*111) for g in G]);bl=collections.defaultdict(list)
  for i,w in enumerate(W): bl[w['b']].append(i)
  cen={}
  for b,I in bl.items():
    pt=[xy[S[i].argmax()] for i in I if S[i].max()>93 and (S[i]>90).sum()==1]
    if len(pt)>=4:
      m=np.median(pt,0);pt=np.array(pt);r=np.hypot(*(pt-m).T);cen[b]=(m,max(9,np.percentile(r,70)*1.5))
  for b,I in bl.items():
    if b in cen:
      m,r=cen[b];d=np.hypot(*(xy-m).T);S[I]-=np.clip((d-r)*1.6,0,60).astype(np.float32)
  ri,ci=linear_sum_assignment(-S);R={}
  for i,j in zip(ri,ci):
    if S[i,j]>=78: R[i]=(G[j][0],float(S[i,j]))
  return dn,R
if __name__=='__main__':
  V=pd.read_pickle(B+'/out/vill.pkl');V=V[V.GP_NAME.notna()&(V.GP_NAME.astype(str).str.len()>1)]
  V=V.assign(st=V.stname.map({'UTTAR PRADESH':'up','BIHAR':'br'}),p=V.t_pop2011.clip(lower=1));Gs=collections.defaultdict(list)
  for (s,dn,c),g in V[V.st.notna()].groupby(['st','dtname','GP_CODE']): Gs[(s,dn)].append((c,g.GP_NAME.iloc[0],np.average(g.Long,weights=g.p),np.average(g.Lat,weights=g.p)))
  W=collections.defaultdict(list)
  d=pd.read_parquet(D+'in-rolls__local_elections_up/data/build/gp_enriched/gp_head_candidates_2021.parquet').sort_values('vote_percentage',ascending=False)
  F={};bad=0
  for k,g in d.groupby('key',sort=False):
    w=g[g.result=='विजेता']
    if len(w)!=1: bad+=1;continue
    w=w.iloc[0];r=g[g.result=='उपविजेता'];r=r.iloc[0] if len(r) else None;dn=UPN[nz(w.district_name)]
    x=dict(lat=[w.gp_name_eng or rom(w.gp_name),rom(w.gp_name)],h=str(w.gp_name),b=nz(w.block_name),be=w.block_name_eng,w=[w.candidate,w.elected_sarpanch_name_eng],v=w.vote_percentage,pc=w['Unnamed: 15'],r=None if r is None else [r.candidate,r.vote_percentage],n=len(g),res=w.gp_reservation_status_eng)
    W[('up',dn)].append(x);F[(dn,x['b'],nz(w.gp_name))]=x
  u=pd.read_parquet(D+'in-rolls__local_elections_up/data/release/2015/gram_panchayat_head_declared_winner.parquet');m15=0;new=0
  st=lambda s:nz(re.sub(r'^\s*\d+\s*-\s*','',str(s)));have={k[1] for k in W}
  for q in u.itertuples():
    dn=UPN[nz(q.district_name_raw)];o=[q.candidate_name_raw,q.valid_votes_raw,q.vote_percentage_raw];x=F.get((dn,st(q.block_name_raw),st(q.body_name_raw)))
    if x: x['o']=o;m15+=1
    elif dn not in have: W[('up',dn)].append(dict(lat=[rom(st(q.body_name_raw))],h=st(q.body_name_raw),b=st(q.block_name_raw),be='',w=None,o=o));new+=1
  print('UP 2021 GPs',len(F),'skipped',bad,'2015 joined',m15,'2015-only districts',new)
  E=D+'in-rolls__local_elections_bihar/data/release/'
  se=pd.read_parquet(E+'2021/seats.parquet');print(se.post_id.value_counts().to_dict());rr=pd.read_parquet(E+'2021/result_rows.parquet',columns=['post_id','post_name']).drop_duplicates();print(rr.to_dict('records'))
  wi=pd.read_parquet(E+'2021/winners.parquet');print(wi.winner_basis.value_counts().to_dict());pickle.dump((dict(Gs),dict(W)),open(B+'/out/v1a.pkl','wb'))
  with Pool() as p: R=dict(p.map(one,[(k,W[k],Gs.get(k,[])) for k in sorted(W)],chunksize=1))
  pickle.dump(R,open(B+'/out/v1up.pkl','wb'));t=sum(len(W[k]) for k in W);m=sum(len(r) for r in R.values());print('UP linked',m,'of',t,'%.3f'%(m/t))
  print(sorted([(k[1],len(W[k]),len(Gs.get(k,[])),round(len(R[k])/len(W[k]),2)) for k in W],key=lambda x:x[3])[:12],time.time()-T)
  k=('up','Varanasi');g={x[0]:x[1] for x in Gs[k]};print([(W[k][i]['lat'],g[c],round(s)) for i,(c,s) in list(R[k].items())[::60]]);print([(W[k][i]['lat'],g[c],round(s)) for i,(c,s) in sorted(R[k].items(),key=lambda z:z[1][1])[:8]])
