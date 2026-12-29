# school test of December 2024 by district, people killed on the road, electric vehicles, air passengers → added to data/life.json
# reads pk24.csv, accm.csv, acc.csv, fuel.csv and air.csv of the India Data Portal (work/lang/)
import json,re,collections,pandas as pd
B='work/';R='./';DM={str(int(k)):v for k,v in json.load(open(B+'lang/dm.json')).items()};ids={g['properties']['i']:g['properties']['n'] for o in json.load(open(R+'data/local.json'))['objects'].values() for g in o['geometries'] if str(g['properties'].get('i','')).startswith('d-')} if 0 else None
LF=json.load(open(R+'data/life.json'));ours=set(LF['d'])
SC=dict(an='Andaman And Nicobar Islands',ap='Andhra Pradesh',ar='Arunachal Pradesh',br='Bihar',ch='Chandigarh',cg='Chhattisgarh',ga='Goa',gj='Gujarat',hr='Haryana',hp='Himachal Pradesh',jk='Jammu And Kashmir',jh='Jharkhand',ka='Karnataka',kl='Kerala',la='Ladakh',ld='Lakshadweep',mp='Madhya Pradesh',mh='Maharashtra',mn='Manipur',ml='Meghalaya',mz='Mizoram',nl='Nagaland',od='Odisha',py='Puducherry',pb='Punjab',rj='Rajasthan',sk='Sikkim',tn='Tamil Nadu',ts='Telangana',dn='The Dadra And Nagar Haveli And Daman And Diu',tr='Tripura',up='Uttar Pradesh',uk='Uttarakhand',wb='West Bengal',dl='Delhi');SC['as']='Assam'
nz=lambda s:re.sub(r'[^a-z]','',str(s).lower().replace('&','and').replace('the dadra','dadra'));CO={nz(v):k for k,v in SC.items()};CO.update({nz('Andaman & Nicobar Island'):'an',nz('Dadra and Nagar Haveli and Daman and Diu'):'dn',nz('UT of DNH and DD'):'dn',nz('NCT of Delhi'):'dl',nz('Orissa'):'od',nz('Pondicherry'):'py'})
def st(n):
    k=CO.get(nz(n));return k
AL={'as:Kamrup Metro':'kamrup-metropolitan','as:Sribhumi':'sribhumi','as:Bajali':'bajali','br:Kaimur (Bhabua)':'kaimur','br:Pashchim Champaran':'west-champaran','br:Purbi Champaran':'east-champaran','cg:Balodabazar-Bhatapara':'baloda-bazar','cg:Balrampur-Ramanujganj':'balrampur','cg:Dakshin Bastar Dantewada':'dantewada','cg:Korea':'koriya','cg:Uttar Bastar Kanker':'kanker','gj:Kachchh':'kutch','gj:Mahesana':'mehsana','ka:Bengaluru South':'ramanagara','la:Leh Ladakh':'leh','ld:Lakshadweep District':'lakshadweep','od:Anugola':'angul','od:Baleshwar':'balasore','od:Baragada':'bargarh','od:Debagada':'deogarh','od:Kataka':'cuttack','od:Sundaragada':'sundargarh','pb:S.A.S Nagar':'sahibzada-ajit-singh-nagar','up:Kheri':'lakhimpur-kheri','tn:Villupuram':'viluppuram','tn:Viluppuram':'viluppuram'}
a=pd.read_csv(B+'lang/pk24.csv',low_memory=False);K=[('Grade 3','Language'),('Grade 3','Maths'),('Grade 6','Language'),('Grade 6','Maths'),('Grade 6','The World Around Us'),('Grade 9','Language'),('Grade 9','Maths'),('Grade 9','Science'),('Grade 9','Social Science')]
o=a[a.group=='All students'];print('states not known',{n for n in a.state_name.unique() if not st(n)});V={};miss=[];S={}
for r in o.itertuples():
    k=(r.grade,r.subject)
    if k not in K:print('?',k);continue
    j=K.index(k);S.setdefault('in',[None]*9)[j]=int(r.national_score)
    if r.state_score==r.state_score:S.setdefault(st(r.state_name),[None]*9)[j]=int(r.state_score)
    c='' if r.district_code!=r.district_code else str(int(r.district_code));sc=st(r.state_name);i={'Nayagada':'d-od-nayagarh','Yanam':'d-py-yanam'}.get(r.district_name) or ('d-%s-%s'%(sc,AL[sc+':'+str(r.district_name)]) if sc+':'+str(r.district_name) in AL else None) or DM.get(c)
    if not i or i not in ours or i.split('-')[1]!=sc:
        g='d-'+sc+'-'+re.sub(r'[^a-z]+','-',str(r.district_name).lower()).strip('-');i=g if g in ours else i
    if not i or i not in ours or i.split('-')[1]!=st(r.state_name):miss.append((r.state_name,r.district_name,c,i));continue
    if r.district_score==r.district_score:
        v=V.setdefault(i,[None]*9)
        if v[j] is not None and v[j]!=int(r.district_score):print('twice',i,k,v[j],r.district_score,r.district_name)
        v[j]=int(r.district_score)
V.pop('d-mh-mumbai',None) # Mumbai City and Mumbai Suburban are tested apart, the map draws them as one
print('districts',len(V),'of',len(ours),'not placed',sorted({m[:3] for m in miss}));print('without',sorted(ours-set(V)))
print('India',dict(zip(K,S['in'])));G={}
for gt,g in a[a.group!='All students'].groupby(['group_type','group']):
    G[g.group.iloc[0]]=[int(q.national_score.iloc[0]) if len(q:=g[(g.grade==k[0])&(g.subject==k[1])]) else None for k in K]
print(G)
SG={}
for r in a[a.group.isin(['State Govt','Private Recognised','Girls','Boys'])].drop_duplicates(['state_name','grade','subject','group']).itertuples():
    if r.state_score==r.state_score:SG.setdefault(st(r.state_name),{}).setdefault({'State Govt':'g','Private Recognised':'p','Girls':'f','Boys':'m'}[r.group],[None]*9)[K.index((r.grade,r.subject))]=int(r.state_score)
SCO=V
f=pd.read_csv(B+'lang/fuel.csv',low_memory=False);E=['Electric(BOV)','Pure EV','Fuel Cell Hydrogen'];EV={}
for n,(a0,a1) in {'26':('2025-04','2026-03'),'h':('2026-04','2026-09'),'25':('2024-06','2025-03')}.items():
    q=f[(f.date.str[:7]>=a0)&(f.date.str[:7]<=a1)];q=q.assign(c=q.state_name.map(st));u=q[q.c.isna()].state_name.unique()
    if len(u):print('vehicles?',u)
    t=q.groupby('c').registrations.sum();e=q[q.registration_type.isin(E)].groupby('c').registrations.sum()
    for c in t.index:EV.setdefault(c,{})[n]=[int(e.get(c,0)),int(t[c])]
    EV.setdefault('in',{})[n]=[int(e.sum()),int(t.sum())]
print('EV India',EV['in'],{c:round(100*v['26'][0]/v['26'][1],1) for c,v in EV.items() if '26' in v})
p=R+'data/life.json';J=json.load(open(p))
M='''Adampur (Jalandhar)=Sri Guru Ravidas|Agartala=Maharaja Bir Bikram|Ahmedabad=Sardar Vallabhbhai Patel International|Aizawl (Lengpui)=Lengpui|Amritsar=Sri Guru Ram Dass Jee International|Ayodhya=Maharishi Valmiki International|Bagdogra=Bagdogra International|Barapani (Shillong)=Shillong|Bareilly(CE)=Bareilly|Bengaluru (BIAL)=Kempegowda International|Bengaluru (HAL)=HAL|Bhatinda=Bathinda|Bhopal=Raja Bhoj|Bhubaneswar=Biju Patnaik|Bhuntar (Kullu Manali)=Kullu–Manali|Bilaspur=Bilasa Devi Kevat|Chandigarh=Shaheed Bhagat Singh International|Chennai=Chennai International|Coimbatore=Coimbatore International|Cuddapah=Kadapa|Dehradun=Jolly Grant|Delhi (DIAL)=Indira Gandhi International|Mohanbari (Dibrugarh)=Dibrugarh|Durgapur=Kazi Nazrul Islam|Gaggal (Kangra)=Kangra|Goa (Dabolim)=Dabolim|Goa (Mopa)=Manohar International|Guwahati=Lokpriya Gopinath Bordoloi International|Gwalior=Rajmata Vijaya Raje Scindia|Hubbali=Hubli|Hyderabad (Begumpet)=Begumpet|Hyderabad (GHIAL)=Rajiv Gandhi International|Imphal=Bir Tikendrajit International|Indore=Devi Ahilyabai Holkar|Itanagar (Hollongi-Donyi Polo)=Donyi Polo|Jaipur=Jaipur International|Jamshedpur=Sonari|Jharsuguda=Veer Surendra Sai|Kalaburagi (Gulbarga)=Kalaburagi|Kannur (KIAL)=Kannur International|Kanpur (Chakeri)=Kanpur|Kanpur (Civil)=Kanpur|Keshod (Junagarh)=Keshod|Kochi (CIAL)=Cochin International|Kolkata=Netaji Subhas Chandra Bose International|Kozhikode=Kozhikode International|Kushinagar=Kushinagar International|Lakhimpur (Lilabari)=Lilabari|Leh=Kushok Bakula Rimpochee|Lucknow=Chaudhary Charan Singh International|Ludhiana (Halwara)=Halwara|Madurai=Madurai International|Mangaluru=Mangaluru International|Mumbai (MIAL)=Chhatrapati Shivaji Maharaj International|Nagpur (MIPL)=Dr. Babasaheb Ambedkar International|Nanded=Shri Guru Gobind Singh Ji|Nasik (HAL Ozar)=Nashik|Navi Mumbai (NMIAL)=Navi Mumbai International|Noida (NIAL)=Noida International|Patna=Jay Prakash Narayan|Pithoragarh=Naini-Saini|Port Blair=Veer Savarkar International|Purnea=Purnia|Raipur=Swami Vivekananda|Rajkot=Rajkot International|Rajkot (Hirasar)=Rajkot International|Ranchi=Birsa Munda|Shivamogga=Rashtrakavi Kuvempu|Sholapur=Solapur|Srinagar=Srinagar International|Surat=Surat International|Thiruvananthapuram=Thiruvananthapuram International|Tiruchirappalli=Tiruchirappalli International|Tuticorin=Thoothukudi|Udaipur=Maharana Pratap|Varanasi=Lal Bahadur Shastri|Vijayanagar=Jindal Vijaynagar|Visakhapatnam=Alluri Sitarama Raju International'''
M=dict(x.split('=') for x in M.split('|'));D=json.load(open(R+'data/dev.json'))['p'];pin={q[1]:(i,q[5]) for i,q in enumerate(D) if q[0]==3}
a=pd.read_csv(B+'lang/air.csv',low_memory=False);a['m']=a.date.str[:7];mo=sorted(a.m.unique());T=a.groupby('m').passengers.sum();a['f']=a.m.map(lambda m:int(m[:4])-(int(m[5:])<4))
V=collections.defaultdict(lambda:[0]*10);no=collections.Counter()
for (n,f),v in a.groupby(['airport_name','f']).passengers.sum().items():
    q=pin.get(M.get(n,n)+(' Airport' if n!='Juhu' else ' Aerodrome'))
    if not q:no[n]+=v;continue
    if f>=2017:V[q[0]][f-2017]+=v
print('no pin',dict(no),'months',mo[0],mo[-1],len(mo),'airports',len(V));y=[sum(v[k] for v in V.values()) for k in range(10)];print('crore by year',[round(q/1e7,2) for q in y])
J['e']=SCO;J['es']=S;J['eg']={k:v for k,v in G.items() if k in('State Govt','Private Recognised','Girls','Boys','Rural','Urban')}
J['esg']={s:{k:v for k,v in g.items() if k in'gp'} for s,g in SG.items()}
# road deaths 2018 to 2024: the table by state counts Delhi and Chandigarh twice (proved by the table by vehicle for 2021, 2022 and 2024), so they are halved; the sums are then the published totals
A=pd.read_csv(B+'lang/acc.csv',low_memory=False);A=A[A.type_of_accident=='Road Accidents'];Y=range(2018,2025);RD={}
for q in A.itertuples():
    c=st(q.state_name)
    if q.died==q.died and q.year<2021:RD.setdefault(c,{})[int(q.year)]=int(q.died)//(2 if c in('dl','ch') else 1)
W=pd.read_csv(B+'lang/accm.csv',low_memory=False)
for (n,y),v in W.groupby(['state_name','year']).died.sum().items():RD.setdefault(st(n),{})[int(y)]=int(v)
RD['in']={y:sum(v.get(y,0) for k,v in RD.items() if k!='in') for y in Y};RD['in'][2019]+=20
print('road deaths',RD['in']);assert [RD['in'][y] for y in(2018,2019,2020,2021,2023,2024)]==[152780,154732,133201,155622,173826,175142]
MO={'Two Wheeler':0,'Pedestrian':1,'Suv / Car / Jeep / Etc.':2,'Truck/Lorry/Mini Truck':3,'Three Wheeler/Auto Rickshaw':4,'Bus':5};RM={}
for q in W[W.year==2024].itertuples():
    for c in(st(q.state_name),'in'):RM.setdefault(c,[0]*7)[MO.get(q.mode_of_transport,6)]+=int(q.died)
POP=json.load(open(R+'data/rolls.json'));print('per lakh',{c:round(1e5*v[2024]/(1e3*(POP['india'][0] if c=='in' else POP['p'][c][0])),1) for c,v in RD.items() if c=='in' or c in POP['p']});print({c for c in RD if c!='in' and c not in POP['p']})
J['rd']={c:[v.get(y) for y in Y]+[round(1e5*v[2024]/(1e3*(POP['india'][0] if c=='in' else POP['p'][c][0])),1) if c=='in' or c in POP['p'] else None] for c,v in RD.items()};J['rm']=RM
J['ev']={c:v.get('26',[0,0])+v.get('h',[0,0]) for c,v in EV.items()}
J['air']=dict(m=[int(round(T[m]/1e3)) for m in mo],a={str(k):[int(q) for q in v] for k,v in sorted(V.items())})
s=json.dumps(J,ensure_ascii=False,separators=(',',':'));open(p,'w',encoding='utf-8').write(s);import gzip;print(len(s),len(gzip.compress(s.encode())),J['rm']['in'],J['ev']['in'])
top=sorted(V.items(),key=lambda q:-q[1][8])[:6];print([(D[k][1],round(v[0]/1e5),round(v[8]/1e5)) for k,v in top])
