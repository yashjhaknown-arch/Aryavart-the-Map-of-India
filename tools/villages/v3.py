# district files: village polygons + council, ward and town results
import sys,pickle,json,re,os,collections,shapely,pandas as pd,numpy as np,subprocess,time
from shapely.geometry import mapping
from rapidfuzz import fuzz
from multiprocessing import Pool
B=sys.argv[1];O=sys.argv[2];D=B+'/dl/';T=time.time()
sys.path.insert(0,B);import v1
nz,rom=v1.nz,v1.rom
SH={'Faizabad':'Ayodhya','Kheri':'Lakhimpur Kheri','Mahrajganj':'Maharajganj','Shrawasti':'Shravasti','Bara Banki':'Barabanki','Kaimur (bhabua)':'Kaimur','Pashchim Champaran':'West Champaran','Purba Champaran':'East Champaran'}
RS={'Unreserved':0,'Female':1,'Other Backward Class':2,'Other Backward Class Female':3,'Scheduled Caste':4,'Scheduled Caste Female':5,'Scheduled Tribe':6,'Scheduled Tribe Female':7}
def rb(s):
  if not isinstance(s,str): return -1
  s=nz(s);w='महिला' in s;return (4 if 'जाति' in s and 'जन' not in s else 6 if 'जन' in s else 2 if 'पिछ' in s else 0)+w
PT={'भारतीय जनता पार्टी':'BJP','समाजवादी पार्टी':'SP','बहुजन समाज पार्टी':'BSP','भारतीय राष्ट्रीय कांग्रेस':'INC','निर्दलीय':'IND','राष्ट्रीय लोक दल':'RLD','आम आदमी पार्टी':'AAAP','पीस पार्टी':'PECP','राष्ट्रीय जनता दल':'RJD','ऑल इंडिया मजलिस-ए-इत्तेहादुल मुस्लिमीन':'AIMIM','ऑल इण्डिया फारवर्ड ब्लाक':'AIFB','शिव सेना':'SHS'};PT={nz(k):v for k,v in PT.items()}
hs=lambda s:re.sub(r'\s+',' ',str(s)).strip()
tt=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in re.sub(r'(?i)[\s\xa0]*panchayat\s*$','',str(s)).replace('\xa0',' ').split())
b4tc=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in str(s).split())
def fl(v):
  try: x=float(str(v));return 0 if x!=x else x
  except ValueError: return 0
iv=lambda v:int(fl(v))
M23={'Agra':('Hemalata Diwakar','Lata Balmiki','BSP'),'Aligarh':('Prashant Singhal','Jameer Ullah Khan','SP'),'Faizabad':('Girishpati Tripathi','Ashish Pandey','SP'),'Bareilly':('Umesh Gautam','Iqbal Singh Tomar','IND'),'Firozabad':('Kamini Rathore','Mashroor Fatima','SP'),'Ghaziabad':('Sunita Dayal','Nisara Khan','BSP'),'Gorakhpur':('Dr. Manglesh Srivastava','Kajal Nishad','SP'),'Jhansi':('Bihari Lal Arya','Arvind Kumar','INC'),'Kanpur Nagar':('Pramila Pandey','Vandana Bajpai','SP'),'Lucknow':('Sushma Kharkwal','Vandana Mishra','SP'),'Meerut':('Harikant Ahluwalia','Anas','AIMIM'),'Moradabad':('Vinod Agrawal','Rizwan Kuraishi','INC'),'Prayagraj':('Ganesh Kesarwani','Ajay Srivastava','SP'),'Saharanpur':('Dr. Ajay Kumar Singh','Khadeeja Masood','BSP'),'Shahjahanpur':('Archana Verma','Nikhat Iqbal','INC'),'Varanasi':('Ashok Tiwari','Anil Srivastava','SP'),'Mathura':('Vinod Agarwal','Raja Mohtasim Ahmed','BSP')}
MB={'Patna':('Patna','Sita Sahu'),'Gaya':('Gaya','Ganesh Paswan'),'Purnia':('Purnia','Vibha Kumari'),'Nalanda':('Bihar Sharif','Anita Devi'),'Rohtas':('Sasaram','Kajal Kumari'),'Purba Champaran':('Motihari','Priti Gupta'),'Samastipur':('Samastipur','Anita Ram'),'Madhubani':('Madhubani','Arun Rai'),'Saran':('Chapra','Rakhi Gupta'),'Begusarai':('Begusarai','Pinki Devi'),'Katihar':('Katihar','Usha Devi Agarwal'),'Munger':('Munger','Kumkum Devi'),'Bhojpur':('Arrah','Indu Devi'),'Muzaffarpur':('Muzaffarpur','Nirmala Devi Sahu',35777,'Rakesh Kumar',25459),'Darbhanga':('Darbhanga','Anjum Ara'),'Bhagalpur':('Bhagalpur','Dr. Vasundhara Lal'),'Pashchim Champaran':('Bettiah','Garima Devi Sikaria'),'Sitamarhi':('Sitamarhi','Vishal Kumar')}
def job(a):
  slug,fc,rest=a;p=f'{B}/out/v/{slug}.geojson';json.dump(fc,open(p,'w'));o=f'{B}/out/v/{slug}.topo.json'
  r=subprocess.run([B+'/node/node_modules/.bin/mapshaper','-i',p,'name=v','snap','-clean','overlap-rule=min-area','sliver-control=0','gap-fill-area=0.02km2','allow-empty','-simplify','weighted','keep-shapes','18%','-o',o,'format=topojson','quantization=20000'],capture_output=True,text=True)
  t=json.load(open(o));t['d']=rest;s=json.dumps(t,ensure_ascii=False,separators=(',',':'));open(f'{O}/data/v/{slug}.json','w').write(s);os.remove(p);return slug,len(s),sum(1 for g in t['objects']['v']['geometries'] if not g.get('type'))
if __name__=='__main__':
  V=pd.read_pickle(B+'/out/vill.pkl');V['st']=V.pc11_s_id.map({'09':'up','10':'br'});own={s:set(x) for s,x in {'up':[d for d in v1.UPD.values()],'br':None}.items() if x}
  WB,RB,OB=pickle.load(open(B+'/out/v2.pkl','rb'));own['br']={k[1] for k in WB}
  V.loc[[d not in own[s] if isinstance(d,str) else True for s,d in zip(V.st,V.dtname)],'dtname']=None
  for key in(['pc11_d_id','pc11_sd_id'],['pc11_d_id']):
    m=V[V.dtname.notna()].groupby(key).dtname.agg(lambda s:s.value_counts().index[0]);na=V.dtname.isna();k=V.loc[na,key].apply(tuple,axis=1) if len(key)>1 else V.loc[na,key[0]];V.loc[na,'dtname']=k.map(m.to_dict())
  print('no district',V.dtname.isna().sum(),V.groupby('st').dtname.nunique().to_dict());V=V[V.dtname.notna()]
  from scipy.spatial import cKDTree
  cp=shapely.centroid(V.g.values);xy=np.c_[shapely.get_x(cp)*.9,shapely.get_y(cp)];nn=cKDTree(xy).query(xy,k=17)[1][:,1:];lab=V.dtname.values.astype(object).copy();sts=V.st.values;ch=0
  for _ in range(3):
    new=lab.copy()
    for i in range(len(lab)):
      c=collections.Counter(lab[nn[i]][sts[nn[i]]==sts[i]])
      if c.get(lab[i],0)<=4 and c and c.most_common(1)[0][1]>=9: new[i]=c.most_common(1)[0][0];ch+=1
    lab=new
  V['dtname']=lab;print('relabelled villages',ch)
  Gs,WU=pickle.load(open(B+'/out/v1a.pkl','rb'));RU=pickle.load(open(B+'/out/v1up.pkl','rb'))
  UL=collections.defaultdict(list);U=D+'in-rolls__local_elections_up/data/release/2017/'
  for kd,cf,wf in((2,'municipal_corporation_mayor','municipal_corporation_ward_member'),(1,'municipal_council_chair','municipal_council_ward_member'),(0,'nagar_panchayat_chair','nagar_panchayat_ward_member')):
    w=pd.read_parquet(U+wf+'_declared_winner.parquet');ws=collections.defaultdict(list)
    for q in w.itertuples(): ws[(nz(q.district_name_raw),nz(q.body_name_raw))].append([hs(q.ward_name_raw),hs(q.candidate_name_raw),PT.get(nz(q.party_raw),'IND'),iv(q.valid_votes_raw),fl(q.vote_percentage_raw)])
    c=pd.read_parquet(U+cf+'_declared_winner.parquet');seen=set()
    for q in c.itertuples():
      k=(nz(q.district_name_raw),nz(q.body_name_raw));seen.add(k);L=ws.get(k,[]);L.sort(key=lambda r:int(re.match(r'\d+',r[0])[0]) if re.match(r'\d+',r[0]) else 999)
      UL[v1.UPN[k[0]]].append(dict(h=hs(q.body_name_raw),k=kd,m=[2017,hs(q.candidate_name_raw),PT.get(nz(q.party_raw),'IND'),iv(q.valid_votes_raw),fl(q.vote_percentage_raw)],w=L))
    print(cf,len(c),'wards w/o chair',sum(len(v) for k,v in ws.items() if k not in seen))
  pw=pd.read_parquet(D+'in-rolls__local_elections_bihar/data/release/urban/patna/winners.parquet');pw=pw[pw.election_year==2022];pw=[['Ward '+str(a),hs(b),'',iv(v),0] for a,b,v in zip(pw.ward_id,pw.candidate_name,pw.votes)]
  J=[];idx={};stat=collections.Counter()
  EN={'मेरठ': 'Meerut', 'लखनऊ': 'Lucknow', 'वृन्दावन-मथुरा': 'Mathura Vrindavan', 'अफजलगढ': 'Afzalgarh', 'गौरीगंज': 'Gauriganj', 'जायस': 'Jais', 'मऊ': 'Maunath Bhanjan', 'मिश्रिख नौमिषारण्य': 'Misrikh Naimisharanya', 'विसंवा': 'Biswan', 'खोड़ा- मकनपुर': 'Khoda Makanpur', 'मीरजापुर': 'Mirzapur', 'राबर्टस गंज': 'Robertsganj', 'फरुखाबाद': 'Farrukhabad', 'रसडा': 'Rasra', 'करनैलगंज': 'Colonelganj', 'उरई': 'Orai', 'आंवला': 'Aonla', 'इटावा': 'Etawah', 'पं० दीनदयाल उपाध्याय नगर': 'Pt. Deen Dayal Upadhyay Nagar', 'गुरसरांय': 'Gursarai', 'बदायू': 'Budaun', 'बनकटी': 'Bankati', 'चिरैयाकोट': 'Chiraiyakot', 'वलीदपुर': 'Walidpur', 'अगवानपुर': 'Agwanpur', 'कॉठ': 'Kanth', 'पाकबड़ा': 'Pakbara', 'उमरी कलां': 'Umri Kalan', 'बरियारपुर': 'Bariarpur', 'घोसिया': 'Ghosia', 'ज्ञानपुर': 'Gyanpur', 'नई बाजार भदोही': 'Nai Bazar', 'सुरियावां भदोही': 'Suriyawan', 'अजमतगढ': 'Azmatgarh', 'फलावदा': 'Phalauda', 'शाहजहाँपुर': 'Shahjahanpur (Meerut)', 'कस्बा संग्रामपुर उर्फ उनवल': 'Unwal', 'मानिकपुर': 'Manikpur', 'रिसिया': 'Risia', 'विसण्डा': 'Bisanda', 'बेलहरा': 'Belhara', 'हैदरगढ': 'Haidergarh', 'सुल्तानपुर चिलकाना': 'Chilkana Sultanpur', 'बैरिया': 'Bairia', 'रेवती': 'Reoti', 'परसपुर': 'Paraspur', 'सोनौली': 'Sonauli', 'बदलापुर': 'Badlapur', 'शेरगढ': 'Shergarh', 'शीशगढ': 'Shishgarh', 'इकदिल': 'Ekdil', 'लालगंज': 'Lalganj', 'छर्रा': 'Chharra', 'विजयगढ': 'Vijaigarh', 'चायल': 'Chail', 'दिलदार नगर': 'Dildarnagar', 'रुधौली बाजार': 'Rudhauli', 'इलाहाबाद': 'Prayagraj'}
  for (st,dn),g in V.groupby(['st','dtname']):
    slug=re.sub(r'[^a-z]+','-',SH.get(dn,dn).lower()).strip('-');W=(WU if st=='up' else WB)[(st,dn)];R=(RU if st=='up' else RB)[(st,dn)]
    gn={c:n for c,n,_,_ in Gs.get((st,dn),[])};P=[];where={}
    for i,x in enumerate(W):
      l=R.get(i);nm=tt(gn[l[0]]) if l else tt(x['lat'][0])
      if l: where[l[0]]=i
      if st=='up':
        e=[2021,hs(x['w'][0]),iv(x['v']),round(float(x['pc']),1) if x['pc']==x['pc'] else 0,hs(x['r'][0]) if x['r'] else 0,iv(x['r'][1]) if x['r'] else 0,x['n'],hs(x['w'][1]) if isinstance(x['w'][1],str) else 0] if x['w'] else 0
        o=x.get('o');o=[2015,hs(o[0]),iv(o[1]),round(fl(o[2]),1)] if o else 0
        P.append([nm,x['h'],tt(x['be']) if x['be'] else x['b'],RS.get(x.get('res'),-1),e,o,round(l[1]) if l else 0])
      else:
        f=lambda q:0 if not q else [2021,q['w'],iv(q['v']),round(100*q['v']/q['s'],1) if q['v'] and q['s'] else 0,q['r'][0] if q['r'] else 0,q['r'][1] if q['r'] else 0,q['n']]
        o=x.get('o');o=[2016,b4tc(o[0]),iv(o[1]),0] if o else 0
        P.append([nm,x['h'],x['b'],rb(x.get('res')),f(x['r21']),o,round(l[1]) if l else 0,f(x['sar']),[[n]+((f(q) or [0,'Vacant or not listed',0,0,0,0,0])[1:]) for n,q in x['wards']]])
    F=[];tw=[]
    for q in g.itertuples():
      t=q.tv>='800000';nm=q.tv_name if not isinstance(q.vilname,str) else q.vilname;pr=dict(n=tt(nm))
      if t: pr['t']=1;tw.append((tt(nm),len(F)))
      if q.t_pop2011==q.t_pop2011: pr['p']=int(q.t_pop2011)
      if q.GP_CODE in where: pr['g']=where[q.GP_CODE];stat[st+'v']+=1
      elif not t: stat[st+'x']+=1
      F.append(dict(type='Feature',properties=pr,geometry=mapping(q.g)))
    T2=[]
    for u in UL[dn]:
      if st=='up' and u['h'] in EN: u['n']=EN[u['h']]
    for u in UL[dn] if st=='up' else ([dict(h='',k=2,n=MB[dn][0],m=[2022,MB[dn][1],'',MB[dn][2] if len(MB[dn])>2 else 0,0]+(list(MB[dn][3:]) or []),w=pw if dn=='Patna' else [])] if dn in MB else []):
      best=max(tw,key=lambda z:fuzz.ratio(v1.key(z[0]),v1.key(u.get('n') or rom(u['h']))),default=None);sc=fuzz.ratio(v1.key(best[0]),v1.key(u.get('n') or rom(u['h']))) if best else 0
      n=u.get('n') or (best[0] if sc>=75 else tt(rom(u['h'])));r=dict(n=n,h=u['h'],k=u['k'],m=u['m'],w=u['w'])
      if sc>=75: r['t']=best[1];stat['town']+=1
      else: stat['notown']+=1
      if u['k']==2 and st=='up' and dn in M23: a=M23[dn];r['l']=[2023,a[0],'BJP',a[1],a[2]];M23.pop(dn)
      T2.append(r)
    if dn in M23 and st=='up': a=M23.pop(dn);T2.append(dict(n='Shahjahanpur',h='',k=2,m=0,w=[],l=[2023,a[0],'BJP',a[1],a[2]]))
    ob=[] if st=='up' else [[p,b,n]+(f(q) or [0,'',0,0,0,0,0])[1:] for p,b,n,q in OB[dn]]
    blk=sorted({p[2] for p in P});bi={b:i for i,b in enumerate(blk)}
    for p in P: p[2]=bi[p[2]]
    J.append((f'{st}-{slug}',dict(type='FeatureCollection',features=F),dict(n=SH.get(dn,dn),s=st,b=blk,g=P,u=sorted(T2,key=lambda u:(-u['k'],u['n'])),o=ob)))
    idx[f'{st}-{slug}']=dict(n=SH.get(dn,dn),v=sum(1 for f in F if 't' not in f['properties']),g=len(P),m=len(R),u=len(T2),y=0 if not P else (2021 if any(p[4] for p in P) else 2015),p=int(g.t_pop2011.sum()))
    V.loc[g.index,'slug']=f'{st}-{slug}'
  print(stat,'leftover mayors',list(M23),len(J),time.time()-T);os.makedirs(B+'/out/v',exist_ok=True);os.makedirs(O+'/data/v',exist_ok=True)
  json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(d=s),geometry=mapping(shapely.simplify(q,.0004))) for s,q in zip(V.slug,V.g)]),open(B+'/out/vall.geojson','w'));json.dump(idx,open(B+'/out/didx.json','w'),ensure_ascii=False)
  with Pool(3) as p: R=p.map(job,sorted(J,key=lambda j:-len(j[1]['features'])),chunksize=1)
  z=[r[1] for r in R];print('files',len(z),'MB',sum(z)/1e6,'max',max(z)/1e6,'empty shapes',sum(r[2] for r in R),time.time()-T)
