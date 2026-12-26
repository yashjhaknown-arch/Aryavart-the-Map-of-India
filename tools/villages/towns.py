# earlier town elections -> out/towns.pkl {slug:[{n,k,t or None,y,w:[[ward,name,party,votes,wardname]],p:[year,name,party,votes]}]}
import unicodedata,sys,re,os,gzip,json,struct,pickle,collections,pandas as pd,numpy as np
B=sys.argv[1];sys.path.insert(0,B);import ro,link,v1
from rapidfuzz import fuzz
r=ro.Ro();r.D=pickle.load(open(B+'/out/rod.pkl','rb'));r.dev=v1.rom
R=B+'/dl5/in-rolls_local_elections';asc=lambda s:unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode();cap=lambda s:re.sub(r'\s+',' ',re.sub(r"(^|[\s.(\-'/])([a-z])",lambda m:m[1]+m[2].upper(),re.sub(r'[^\w\s.,()/\'\-]',' ',asc(s)).lower())).strip(' .,-')
def nm(s):
  s=re.sub(r'\d+',' ',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode())
  s=re.sub(r'\(.*?\)|\b(shri|smt|sri|dr|adv|kum|mr|mrs|ms)\b\.?',' ',str(s),flags=re.I);return cap(s)
PN={'indian national congress':'INC','congress':'INC','national congress party':'NCP','bharatiya socialist party':'BSP','bhartiya janata party':'BJP','bharatiya janata party':'BJP','bharitya janta party':'BJP','bharitya janata party':'BJP','shivsena':'SHS','shiv sena':'SHS','biju janata dal':'BJD','am admi party':'AAAP','aam aadmi party':'AAAP','independent':'IND','communist party of india (marxist-leninist) red star':'CPM'}
AB={'CPIM':'CPM','CPI (M)':'CPM','aAP':'AAAP','AAP':'AAAP','GJMM':'GJM','SUCI(C)':'SUCI','NOTA':''}
def pty(a,n):
  n=str(n).lower().strip();a='' if a!=a or a is None else str(a);return PN.get(n) or AB.get(a,a) or ('' if n in('nan','none','-') else 'Others')
rows=[] # state,district,body,type,year,ward,name,party,votes,wardname
t=pd.read_csv(R+'/data/reference/tcpd/tcpd_casi_ulb_v1.1.csv',dtype=str,low_memory=False);ALL=t;t=t[(t.Position=='1')&~t.State_Name.isin(['Delhi','Kerala'])&(t.Poll.fillna('0')=='0')&t.Candidate_Name.notna()&~t.Candidate_Name.fillna('').str.upper().str.contains('NOTA|NONE OF')]
def who(x): return nm(x.Candidate_Name)
W=collections.defaultdict(collections.Counter)
for a,o in zip(ALL.Candidate_Name,ALL.Candidate_Name_O):
  if o==o and a==a:
    x=re.findall('[\u0900-\u097f]+',ro.n(o));y=re.findall("[a-z']+",str(a).lower())
    if len(x)==len(y):
      for p_,q_ in zip(x,y): W[p_][q_]+=1
W={k:c.most_common(1)[0][0] for k,c in W.items() if c.most_common(1)[0][1]>=2 and len(c.most_common(1)[0][0])>1}
print('words learned',len(W))
def hn(s): return nm(' '.join(W.get(z) or str(r(z)) for z in re.findall(r'[^\s,()/.\-]+',ro.n(s))))
SC={'Bihar':'br','Maharashtra':'mh','Rajasthan':'rj','Telangana':'ts','Uttar_Pradesh':'up','West_Bengal':'wb','Madhya_Pradesh':'mp'}
for x in t.itertuples():
  seat='' if x.Seat!=x.Seat or not str(x.Seat).strip() else str(x.Seat).strip();rows.append((SC[x.State_Name],str(x.District).strip(),x.LB_Name,{'MC':2,'MCL':1,'NP':0}[x.LB_Type],int(float(x.Year)) if x.Year==x.Year else 2020,str(x.Ward_No).replace('.0','')+seat,who(x),pty(x.Party_Abbreviation,x.Party_Name),int(float(x.Votes)) if x.Votes==x.Votes else (-1 if x.Status=='Uncontested' else 0),'' if x.Ward_Name!=x.Ward_Name else cap(x.Ward_Name)))
u=pd.read_parquet(B+'/dl5/in-rolls_local_elections_uttarakhand/data/release/ulb_candidates.parquet').fillna('');u=u[u.year==2018];u['v']=pd.to_numeric(u.candidate_votes_raw,errors='coerce').fillna(0)
HP=lambda s:'BJP' if 'भारतीय जनता' in s or 'भाजपा' in s else 'INC' if 'कांग्रेस' in s or 'काँग्रेस' in s else 'IND' if 'निर्दल' in s else 'BSP' if 'बहुजन समाज' in s else 'SP' if 'समाजवादी' in s else 'AAAP' if 'आम आदमी' in s else 'UKKD' if 'क्रान्ति' in s or 'क्रांति' in s else 'Others' if s else ''
for (d,b,w),g in u.groupby(['district_raw','body_name_raw','ward_category_raw']):
  x=g.loc[g.v.idxmax()];m=re.match(r'\s*(\d*)\s*[.\-]?\s*([^(]*)',ro.n(w))
  k=2 if 'निगम' in b else 0 if re.search('न0\s*पं|पंचायत',ro.n(b).replace('०','0')) else 1;q=re.sub(r'न0\s*पा0\s*प0|न0\s*पं0|नगर\s*निगम|नगर\s*पालिका\s*(परिषद)?|नगर\s*पंचायत','',ro.n(b));rows.append(('uk',cap(r(d)),r(q),k,2018,m[1],hn(x.candidate_raw),HP(x.party_raw),int(x.v),cap(r(m[2]))))
o=pd.read_parquet(B+'/dl5/in-rolls_local_elections_odisha/data/release/urban/winners.parquet');OD={'Cuttack':'Cuttack','Berhampur':'Ganjam','Bhubaneswar':'Khordha'}
for x in o[o.year==2022].itertuples(): b=x.body.split()[0];rows.append(('od',OD[b],{'Berhampur':'Brahmapur'}.get(b,b),2,2022,str(x.ward_no),nm(x.winner),pty('',x.winner_party),0,''))
for x in pd.read_parquet(R+'/data/madhya_pradesh/release/urban/winners.parquet').itertuples(): rows.append(('mp',x.body,x.body,2,2022,str(x.ward_no),hn(x.winner),x.party or '',0,''))
for x in pd.read_parquet(B+'/dl5/in-rolls_local_elections_bihar/data/release/urban/patna/winners.parquet').itertuples():
  if x.election_year==2022: rows.append(('br','Patna','Patna',2,2022,str(x.ward_id),hn(x.candidate_name),'',int(np.nan_to_num(getattr(x,'votes',0) or 0)),''))
D=pd.DataFrame(rows,columns='s d b k y w n p v l'.split());print(len(D),D.groupby('s').size().to_dict());a=D[(D.s=='mh')&(D.b=='Akola')];print('Akola 2017',a.p.value_counts().to_dict())
cl=lambda s:re.sub(r'\s+',' ',re.sub(r'(nagar\s*(palika|parishad|nigam|panchayat|parisad)\b|\b(greater|heritage|north|south)\s+(?=nagar)|\b(municipal\s*(corporation|council)|municipality|m\.?\s?c\.?|n\.?p\.?|cantt?|city)\b)|\(.*?\)',' ',str(s).lower())).strip()
# UP chairs and mayors 2017
C=[]
for f,k in(('municipal_corporation_mayor',2),('municipal_council_chair',1),('nagar_panchayat_chair',0)):
  z=pd.read_parquet(f'{B}/dl5/in-rolls_local_elections_up/data/release/2017/{f}_declared_winner.parquet')
  for x in z.itertuples(): C.append((r(x.district_name_raw),r(x.body_name_raw),k,[2017,hn(x.candidate_name_raw),HP(str(x.party_raw)) or 'Others',int(x.valid_votes) if x.valid_votes==x.valid_votes else 0]))
c3=pd.read_parquet(B+'/dl5/in-rolls_local_elections_up/data/build/urban_council_sources/councilors_2023.parquet');c3=c3[c3.is_complete_city]
KD={'Hk0tk0ik0':'BJP','Hkk0t0ik0':'BJP','funZyh;':'IND','c0l0ik0':'BSP','Hkktik':'BJP','l0ik0':'SP','clik':'BSP','dkaxzsl':'INC','dkaxzsl ':'INC','fuZnyh;':'IND','fuZny':'IND','vkik':'AAAP'};N23={}
for c,g in c3.groupby('city'):
  g=g.sort_values('ward_number');q=g.name_encoding.iloc[0]=='unicode';print(c,g.party_raw.value_counts().to_dict());N23['Ayodhya' if q else 'Lucknow']=[[str(x.ward_number),hn(x.winner_name),(HP(x.party_raw) if q else KD.get(x.party_raw.strip(),'?'+x.party_raw)),int(x.votes) if x.votes==x.votes else 0,cap(hn(re.sub(r'^\d+\s*-\s*','',x.ward_name_raw))) if q else ''] for x in g.itertuples()]
# ---- map places
import functools
K=functools.lru_cache(None)(lambda s:link.k(re.sub(r'[^a-z ]','',cl(s))));sim=functools.lru_cache(400000)(lambda a,b:max(fuzz.ratio(a,b),fuzz.ratio(re.sub('[aeiou]','',a),re.sub('[aeiou]','',b))-4 if len(a)>4 and len(b)>4 else 0))
T=collections.defaultdict(list);DN={};V=collections.defaultdict(lambda:collections.defaultdict(list))
for f in sorted(os.listdir(B+'/out/w9')):
  s=f[:-3]
  if s[:2] not in('br','mh','rj','ts','up','wb','mp','uk','od'): continue
  b=gzip.open(f'{B}/out/w9/{f}').read();n=struct.unpack('<I',b[:4])[0];j=json.loads(b[4:4+n]);DN[s]=j['d']['n'];seen={}
  if s[:2]=='up':
    for i,x in enumerate(j['d']['u']): T['up'].append((s,x['n'],i,'u',x['k']))
  else:
    tt=set(j['T']);ut={x.get('t'):i for i,x in enumerate(j['d']['u']) if x.get('t') is not None}
    for i,x in enumerate(j['N']):
      if i in tt: T[s[:2]].append((s,x,i,'t',None))
    for i,x in enumerate(j['N']):
      if i not in tt: V[s[:2]][s].append((s,x,i,'v',None))
OLD={'Bardhaman':'Paschim Bardhaman','Burdwan':'Purba Bardhaman','Midnapore':'Paschim Medinipur','Faizabad':'Ayodhya','Allahabad':'Prayagraj'}
RN={'k. patan':['keshoraipatan'],'pipad shahar':['pipar city'],'maunath bhanjan':['mau'],'mathura':['mathura vrindavan'],'mathura-vrindavan':['mathura vrindavan'],'mau':['maunath bhanjan'],'badaun':['budaun'],'haldwani-kathgodam':['haldwani cum kathgodam'],'bod uppal':['boduppal'],'ayodhya':['faizabad'],'faizabad':['ayodhya'],'prayagraj':['allahabad'],'allahabad':['prayagraj'],'gorakhpur':[],'sambhajinagar':['aurangabad'],'rishra':[],'english bazar':['ingraj bazar'],'englishbazar':['ingraj bazar'],'warangal':['greater warangal'],'greater hyderabad':['hyderabad','greater hyderabad'],'ghmc':['greater hyderabad'],'greater warangal':['warangal'],'kolkata':['kolkata'],'howrah':['haora'],'chandannagar':['chandannagar'],'asansol':['asansol'],'berhampore':['baharampur'],'siliguri':['siliguri'],'bidhannagar':['bidhan nagar']}
for z in '''revati=reoti;devarnias=deoranian;fatehganj east=fatehganj purvi;fatehganj west=fatehganj pashchimi;rudhauli bazar=rudhauli;rudhauli bajar=rudhauli;new bazar bhadohi=nai bazar;naee bajar bhadohi=nai bazar;suriyawan bhadohi=suriyawan;suriyavan bhadohi=suriyawan;sayed raja=saiyad raja;bhatni=bhatni bazar;bhatani=bhatni bazar;thin=patala;karnailganj=colonelganj;karnalganj=colonelganj;night=rath;conch=konch;month=mahona;umbrella=chhata;vrindavan-mathura=mathura vrindavan;vrindavan mathura=mathura vrindavan;lavd=lawar;koth=kanth;swar=suar;unnaav=unnao;jamaaniyaan=zamania;badayu=budaun;jaayas=jais;loney=loni;kosi culls=kosi kalan;devariya=deoria;urai=orai;itava=etawah;visanva=biswan;atha=etah;gurasarany=gursarai;uju=ugu;chayal=chail;vilaram=bilram;bajiraganj=wazirganj;purakaji=purquazi;pally=pali;saraay aakil=sarai aquil;muhammaddab gohana=muhammadabad gohna;avagadh=awagarh;ambehata peer=ambehta;barabar=barwar;madiyahun=mariahu;sultanpur chilakana=chilkana sultanpur;erach=erich;kheeri=kheri;nidhauli culls=nidhauli kalan;ilahabad=prayagraj;jaudapur=zaidpur;gwmc=warangal;shadnagar=farooqnagar;luxer=laksar;gopeshwar=chamoli gopeshwar;badahat uttarkashi=uttarkashi;sojat=sojat;shivganj=sheoganj;mahuwa=mahwa;raxaul=raxaul bazar;bihiyan=behea;dehri dalmiyanagar=dehri;lakhnau=lucknow;allahbad=prayagraj;camry=kemri;sultanpur chilkana=chilkana sultanpur;alum=ailum;mahmuda after=mahmudabad;visanwa=biswan;guldia=gulariya;jaudpur=zaidpur;ajuba=ajhuwa;dual ghat=dohrighat;purkaji=purquazi;phani=pihani;pheasant=titron;burdwan=bardhaman;cooch behar=koch bihar;howrah=haora;wyra=wyra;sojatcity=sojat'''.split(';'): RN.setdefault(z.split('=')[0],[]).append(z.split('=')[1])
DA=dict(z.split('=') for z in '''baliya=Ballia;devariya=Deoria;atha=Etah;itava=Etawah;unnaav=Unnao;lakhnau=Lucknow;jhaansi=Jhansi;gajiyabad=Ghaziabad;gazipur=Ghazipur;badaayun=Budaun;muradabad=Moradabad;prayagaraj=Prayagraj;lakhimpur kheeri=Kheri;lakhimpur kheri=Kheri;udhamsingh nagar=Udham Singh Nagar;paudi gadhwal=Pauri Garhwal;tihari gadhwal=Tehri Garhwal;almoda=Almora;warangal urban=Hanumakonda;warangal rural=Warangal'''.split(';'))
out=collections.defaultdict(list);miss=[];hit=collections.Counter();tot=collections.Counter();low=[]
def place(s,d,b,k):
  d=DA.get(d.lower(),d)
  q=K(b);qs=[q]+[K(z) for z in RN.get(cl(b),[])];best=[]
  for (sl,n,i,ty,kk) in T[s]+([] if V.get(s) is None else [z for sl in V[s] if sim(K(d),K(DN[sl]))>=80 for z in V[s][sl] if z[1][:1].lower()==b[:1].lower()]):
    m=max(sim(z,K(n)) for z in qs) if abs(len(n)-len(b))<12 or ty!='v' else 0
    if m<78 or ty=='v' and m<92: continue
    ds=max(sim(K(d),K(DN[sl])),fuzz.token_set_ratio(d.lower(),DN[sl].lower()))
    best.append((m+(8 if ds>=80 else 0)-(10 if ty=='v' else 0)-(6 if kk is not None and kk!=k else 0),m,ds,sl,n,i,ty))
  best.sort(reverse=True)
  if not best: return None
  t=best[0]
  if t[6]=='v' and t[2]<80: return None
  if t[1]<88 and t[2]<80: return None
  if len(best)>1 and best[1][0]>=t[0]-1 and best[1][3]!=t[3] and t[2]<80: return None
  return t
ch={}
q=D.b.str.extract(r'(?i)^(JAIPUR|JODHPUR|KOTA) (GREATER|HERITAGE|NORTH|SOUTH)');D['w']=np.where(q[1].notna(),q[1].str.title()+' '+D.w,D.w);D['b']=np.where(q[1].notna(),q[0],D.b);G=D[(D.w.str.contains(r'\d')|(D.l!=''))&(D.n!='')].copy();PL={}
for (s,d,b,k),g in G.groupby(['s','d','b','k']):
  pz=g[g.w=='999'];g=g[g.w!='999'];
  if not len(g): continue
  yc=g.groupby('y').size();y=max(z for z in yc.index if yc[z]>=.6*yc.max());g=g[g.y==y].drop_duplicates(['w'] if s!='uk' else ['w','l']);tot[s]+=1;p=place(s,d,b,k)
  if not p: miss.append((s,d,b,len(g)));continue
  hit[s]+=1;key=(p[3],p[6],p[5])
  if p[1]<90: low.append((b,p[4],d,round(p[1])))
  num=lambda w:(re.sub(r'\d.*','',w),int(re.search(r'\d+',w)[0]) if re.search(r'\d+',w) else 999,w)
  e=dict(n=cap(cl(b)) if p[6]!='u' else p[4],k=int(k),ty=p[6],i=int(p[5]),y=int(y),s=p[0],w=[[x.w,x.n,x.p,int(x.v),x.l] for x in sorted(g.itertuples(),key=lambda x:num(x.w))])
  if len(pz): x=pz.iloc[0];e['p']=[int(x.y),x.n,x.p,int(x.v)]
  if key not in PL or (PL[key]['s'],len(PL[key]['w']))<(e['s'],len(e['w'])): PL[key]=e
cm=0;ag=collections.Counter();dif=[]
for d,b,k,c in C:
  p=place('up',d,b,k)
  if not p: continue
  cm+=1;key=(p[3],p[6],p[5]);e=PL.setdefault(key,dict(n=p[4],k=k,ty='u',i=int(p[5]),y=0,s=0,w=[]))
  if e.get('p'): ag['same party' if e['p'][2]==c[2] else 'other']+=1;ag['votes same']+=e['p'][3]==c[3];(e['p'][2]!=c[2] and dif.append((e['n'],e['p'],c)))
  else: ag['added']+=1;e['p']=c
for (sl,_,_),e in PL.items():
  e.pop('s')
  if sl[:2]=='up' and e['n'] in N23 and e['k']==2: e['w']=N23.pop(e['n']);e['y']=2023;print('newer',e['n'],e['w'][:3])
  out[sl].append(e)
pickle.dump(dict(out),open(B+'/out/towns.pkl','wb'))
ck=[c[3][1] for c in C];print('chairs',ck[:30]);print('matched',dict(hit),'of',dict(tot),'chairs',cm,'of',len(C));print('missed',len(miss),[m for m in miss if m[0]!='mh'][:75]);print('chair miss',[c[:2] for c in C if not place('up',*c[:3])]);print(dict(ag),dif[:12],N23.keys());print('wards',sum(len(e['w']) for x in out.values() for e in x));print([ (n,sl) for sl,n,i,ty,k in T['up'] if (sl,'u',i) not in PL][:40],sum((sl,'u',i) not in PL for sl,n,i,ty,k in T['up']))
