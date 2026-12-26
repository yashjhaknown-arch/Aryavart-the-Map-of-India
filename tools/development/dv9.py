# everything of the Development map into one file: roads, railways, airports, ports, power, mines, chips, industry -> data/dev.json
import json,re,pickle,collections,csv,sys,math,shapely,numpy as np
from rbip import table
from topo import feats
exec(open('../tools/development/wt3.py').read().split("if __name__")[0]);wt=tables
D=list(feats('./site/data/local.json'));ID=[p['i'] for p,_ in D];G=np.array([g for _,g in D],object);TR=shapely.STRtree(G);NM={p['i']:p['n'] for p,_ in D}
def at(x,y,mx=1.2):
    c=shapely.points(x,y);r=TR.query(c,predicate='intersects')
    if len(r):return ID[r[0]]
    n=TR.query_nearest(c,max_distance=mx);return ID[n[0]] if len(n) else None
M=json.load(open('./site/data/meta.json'));SN={s['c']:s['n'] for s in M['ls']};flat=lambda s:re.sub(r'[^a-z]','',s.lower().replace('&','and'))
C={flat(n):c for c,n in SN.items()}|{'andamanandnicobarislands':'an','dadraandnagarhaveli':'dn','damananddiu':'dn','jammuandkashmirandladakh':'jk','orissa':'od','delhinct':'dl','nctofdelhi':'dl'}
cod=lambda s:C.get(flat(re.sub(r'[@*#]+','',s)))
ST=collections.defaultdict(dict)
def put(i,key,y0,y1,yl0,yl1):
    R,_=table(i);acc=collections.defaultdict(lambda:[0,0,0])
    for n,v in R.items():
        c=cod(n)
        if n.upper() in('ALL INDIA','TOTAL'):c='in'
        if not c:
            if n not in('Others',):print('??',i,n)
            continue
        a=y0
        if c in('ap','ts') and i in(23593,23594):a='2015'
        g=lambda y:next((v[k] for k in v if k.startswith(y)),None)
        if g(y1) is None:continue
        acc[c][0]+=g(a) or 0;acc[c][1]+=g(y1);acc[c][2]=a
    for c,(p,q,a) in acc.items():ST[c][key]=[yl0 if a==y0 else a,round(p),yl1,round(q)]
put(23593,'nh','2014','2024','2014','2024');put(23594,'rl','2014','2024','2014','2024');put(23589,'pw','2014-15','2024-25','2015','2025')
ST['in']['nh']=['2014',91287,'2025',146560]
# renewables, 30 September 2026
rows=[l.rstrip('\n') for l in open('dl9/re.txt')];tot=next(l for l in rows if l.strip().startswith('Total (MW)'));E=[m.end() for m in re.finditer(r'\d[\d.]*',tot)];print('cols',len(E))
KEY={4:'sol',5:'win',10:'bio',11:'shy',12:'lhy',13:'re'};names='gm rt hy og sol win b1 b2 b3 b4 bio shy lhy re'.split();sm=collections.Counter();pend=''
for i,l in enumerate(rows):
    if l.strip().startswith('Total (MW)'):break
    nums=[(float(m[0]),m.end()) for m in re.finditer(r'\d+\.\d+',l)]
    if not nums:
        if re.search(r'Andaman|Dadra|Daman',l):pend+=' '+re.sub(r'[\d.]','',l).strip()
        continue
    t=re.sub(r'^\s*\d+\s+\d+\s+','',l);n=re.sub(r'\s*\d.*$','',t).strip();c=cod(n) if n else None
    if not c:
        if 'Andaman' in pend or 'Andaman' in l or 'Islands' in l:c='an'
        elif re.search('Dadra|Daman|Diu',pend+l) or not n:c='dn'
        elif 'Others' in l:c='xx'
    if 'Daman' in l or 'Dadra' in l:c='dn'
    if not c:print('row?',l[:90]);continue
    for v,e in nums:
        k=min(range(len(E)),key=lambda j:abs(E[j]-e));sm[names[k]]+=v
        if names[k] in('sol','win','bio','shy','lhy','re'):ST[c][names[k]]=round(ST[c].get(names[k],0)+v,1)
T=[float(m[0]) for m in re.finditer(r'\d[\d.]*',tot)];print('RE check',[(n,round(sm[n],1),T[i]) for i,n in enumerate(names) if n in('sol','win','bio','shy','lhy','re')])
for i,n in enumerate(names):
    if n in('sol','win','bio','shy','lhy','re'):ST['in'][n]=T[i]
for c in list(ST):
    if c!='xx' and 're' not in ST[c]:ST[c]['re']=round(sum(ST[c].get(k,0) for k in('sol','win','bio','shy','lhy')),1)
ST.pop('xx',None)
for c,v in dict(gj=645.36,od=209.40,mh=247.72,ap=207.94,wb=70.70,tn=150.19,ka=50.05,kl=38.06,ga=20.84,py=13.41).items():ST[c]['cg']=v
ST['in']['cg']=1667.80;ST['in']['re0']=76380;ST['in']['sol0']=2820
for c,v in dict(od=34,ka=18,gj=11,mp=10,rj=8,ga=6,ap=5,cg=5,mh=3).items():ST[c]['mb']=v
ST['as']['mb']=1;ST['in']['mb']=101
S=[['National Highways and railway route by state: Reserve Bank of India, Handbook of Statistics on Indian States, 2024–25','https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=23593'],
['Renewable power by state on 30 September 2026: Ministry of New and Renewable Energy','https://mnre.gov.in/static/uploads/2026/12/fb2c462f590fbcb94606aefe9708ca5d.pdf'],
['Port cargo, 2025–26: Ministry of Ports, Shipping and Waterways','https://shipmin.gov.in/'],
['OpenStreetMap, through Overture Maps, December 2026','https://overturemaps.org/'],
['Chip plants: Government of India releases, August 2025 to August 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2258119'],
['Reactors: Department of Atomic Energy in Parliament, February and March 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2223247'],
['Industrial cities: Government of India note on industrial corridors, February 2026','https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026226805701.pdf'],
['Wikipedia lists of airports, expressways, metro systems and ports, read in December 2026','https://en.wikipedia.org/wiki/Expressways_of_India'],
['Textile parks: Ministry of Textiles, March 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2245979'],
['Mines working after auction: Ministry of Mines, May 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2258841'],
['Highways: Ministry of Road Transport, December 2025','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2209837'],
['New ports in Andhra Pradesh: the state’s ports minister, reported by the Deccan Chronicle and Maritime Gateway, 2026','https://www.maritimegateway.com/three-key-ports-on-track-for-2026-launch-ap-minister-janardhan-reddy/'],
['Vadhavan Port: Wikipedia, read in December 2026','https://en.wikipedia.org/wiki/Vadhavan_Port'],
['Bullet train: the railways minister, reported by All India Radio News, 2026','https://newsonair.gov.in/entire-high-speed-rail-corridor-connecting-ahmedabad-mumbai-will-be-completed-by-the-end-of-2029-railways-minister-ashwini-vaishnaw/'],
['Noida airport: Wikipedia, read in December 2026','https://en.wikipedia.org/wiki/Noida_International_Airport'],
['Bhogapuram airport: Air India, 2026','https://www.airindia.com/in/en/newsroom/press-release/Air-India-to-commence-operations-from-Alluri-Sitarama-Raju-International-Airport-at-Bhogapuram-from-17-August.html'],
['Dholera airport: Dholera Master, November 2026','https://www.dholeramaster.com/insights/dholera-airport'],
['Four-lane highways: Ministry of Road Transport, March 2025','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2115215']]
P=[]
def pin(s,n,st,x,y,v,t,src,want=None,only=None):
    d=at(x,y) if x is not None else None
    if want and d!=want and want not in(d or ''):print('PLACE?',n,d,'wanted',want)
    if x is not None and not d:print('no district',n,x,y);d='d-ld-lakshadweep' if 71<x<74 and 8<y<12.5 else None
    if x is not None and not d:return
    P.append([s,n,st,None if x is None else round(x,4),None if y is None else round(y,4),d or only,round(v,1) if v else 0,t,src])
RD,RL,PT,AR,PW,NU,MN,CH,IN=range(9)
# metro, regional and high-speed rail
XY=dict(Agra=(78.01,27.17),Ahmedabad=(72.58,23.03),Bhopal=(77.41,23.24),Chennai=(80.22,13.06),Delhi=(77.21,28.64),Gurgaon=(77.09,28.46),Hyderabad=(78.45,17.42),Indore=(75.87,22.75),Jaipur=(75.79,26.91),Kanpur=(80.30,26.47),Kochi=(76.31,10.0),Kolkata=(88.36,22.56),Lucknow=(80.94,26.85),Mumbai=(72.86,19.12),Meerut=(77.69,28.98),Nagpur=(79.08,21.14),Bengaluru=(77.59,12.97),NaviMumbai=(73.05,19.04),Noida=(77.42,28.50),Patna=(85.15,25.60),Pune=(73.85,18.53),Surat=(72.83,21.19),Thane=(72.98,19.22))
U=wt('dl8/Urban_rail_transit_in_India.txt');n0=n1=0;f=lambda s:float((re.search(r'[\d.]+',s.replace(',','')) or [0])[0] or 0)
for r in U[1][1][2:]:
    n=r[0].strip(' ,')
    if n.startswith('Total') or len(r)<7:continue
    k={'Bhoj Metro':'Bhopal','Namma Metro':'Bengaluru','Gurugram Metro':'Gurgaon','Navi Mumbai Metro':'NaviMumbai'}.get(n,n.replace(' Metro','').split()[0]);a,b=f(r[5]),f(r[6]) if 'km' in r[6] or re.fullmatch(r'\d+(\.\d+)?',r[6]) else 0;n0+=a;n1+=b
    yr=next((re.search(r'\b(19|20)\d\d\b',x)[0] for x in r[6:] if re.search(r'\b(19|20)\d\d\b',x)),'');nm={'Bhoj Metro':'Bhopal metro (Bhoj Metro)','Namma Metro':'Bengaluru metro (Namma Metro)'}.get(n,n.replace(' Metro',' metro'))
    pin(RL,nm,0,*XY[k],a,f'{a:g} km open since {yr}'+(f', {b:g} km more being built' if b else ''),7)
pin(RL,'Surat metro',1,*XY['Surat'],41.9,'41.9 km being built, opening planned for 2027',7);pin(RL,'Thane metro',1,*XY['Thane'],29.5,'29.5 km being built, opening planned for 2029',7)
pin(RL,'Delhi–Meerut regional rapid rail',0,77.50,28.78,82.2,'82 km, fully open since February 2026',7)
ST['in']['mt']=[round(n0+82.15,1),round(n1+41.93+29.5,1)];print('metro',ST['in']['mt'])
for n,x,y,t in[('Mumbai (Bandra Kurla)',72.868,19.066,0),('Thane',73.02,19.19,0),('Virar',72.86,19.46,0),('Boisar',72.79,19.80,0),('Vapi',72.95,20.38,0),('Bilimora',73.02,20.77,1),('Surat',72.94,21.18,1),('Bharuch',73.02,21.68,0),('Vadodara',73.18,22.31,0),('Anand',72.95,22.63,0),('Ahmedabad',72.60,23.03,0),('Sabarmati',72.59,23.08,0)]:pin(RL,n+' bullet train station',1,x,y,0,'Mumbai to Ahmedabad high-speed line, 508 km. '+('On the first stretch to open, planned for August 2027' if t else 'The whole line is due by the end of 2029'),13)
# ports
for n,x,y,v,w in[('Deendayal Port, Kandla',70.22,23.0,160.11,'gj-kutch'),('Paradip Port',86.6838,20.2762,156.45,'jagatsinghapur'),('Jawaharlal Nehru Port, Nhava Sheva',72.9494,18.945,102.01,'raigad'),('Visakhapatnam Port',83.3,17.69,91.17,'visakhapatnam'),('Mumbai Port',72.8429,18.9448,75.15,'mumbai'),('Haldia and Kolkata docks',88.089,22.0376,70.70,'medinipur'),('Chennai Port',80.3,13.0964,57.90,'chennai'),('New Mangalore Port',74.8225,12.9298,50.05,'dakshina'),('Kamarajar Port, Ennore',80.33,13.265,49.08,'thiruvallur'),('V.O. Chidambaranar Port, Thoothukudi',78.19,8.76,43.21,'thoothukkudi'),('Cochin Port',76.262,9.97,38.06,'ernakulam'),('Mormugao Port',73.8025,15.407,20.84,'south-goa')]:pin(PT,n,0,x,y,v,f'Major port. {v:g} million tonnes of cargo in 2025–26',2,w)
for n,x,y,y0,w in[('Mundra Port',69.70,22.745,1998,'kutch'),('Pipavav Port',71.51,20.92,2002,'amreli'),('Hazira Port',72.64,21.10,0,'surat'),('Dahej Port',72.54,21.69,2010,'bharuch'),('Karaikal Port',79.8457,10.8388,2009,'karaikal'),('Jaigad Port',73.2019,17.3008,2006,'ratnagiri'),('Dighi Port',72.9689,18.276,2000,'raigad'),('Dharamtar Port',73.0296,18.7087,2012,'raigad'),('Krishnapatnam Port',80.1206,14.2631,2008,'nellore'),('Gangavaram Port',83.224,17.6366,2009,'ap-'),('Kakinada Port',82.2766,16.9701,1999,'kakinada'),('Dhamra Port',86.9639,20.8313,2011,'bhadrak'),('Gopalpur Port',84.9534,19.2983,2013,'ganjam'),('Kattupalli Port',80.3451,13.312,2012,'thiruvallur')]:pin(PT,n,0,x,y,0,'Run by a company under the state’s ports board'+(f', since {y0}' if y0 else ''),7,w)
pin(PT,'Vizhinjam deep-water port',0,76.9987,8.3707,0,'Opened in 2025. India’s first port built for passing large container ships on to smaller ones',7,'thiruvananthapuram')
pin(PT,'Vadhavan Port',1,72.70,19.93,0,'₹76,220 crore offshore port, begun in August 2024. First stage due around 2029',12,'palghar')
for n,x,y,t,w in[('Ramayapatnam Port',80.06,15.02,'About 80% built in 2026, due to open in December 2026','ap-'),('Machilipatnam Port',81.2163,16.2131,'About 58% built in 2026','ap-krishna'),('Mulapeta Port',84.36,18.56,'About 75% built in 2026','srikakulam'),('Kakinada Gateway Port',82.42,17.17,'About 41% built in 2026, due in March 2028','kakinada')]:pin(PT,n,1,x,y,0,t,11,w)
pin(PT,'Galathea Bay container port',2,93.86,6.80,0,'₹44,000 crore port on Great Nicobar, named the 13th major port in 2024. First stage planned for 2028',7,'an-');pin(PT,'Bahuda Port',2,84.80,19.12,0,'Agreement to develop it signed in September 2025',7,'ganjam')
# airports
A={}
for r in csv.DictReader(open('dl9/airports.csv')):
    if r['iso_country']=='IN':
        for k in(r['ident'],r['icao_code'] if 'icao_code' in r else r['gps_code'],r['iata_code']):
            if k:A.setdefault(k,r)
air=[];miss=[]
for h,R in wt('dl8/List_of_airports_in_India.txt'):
    for r in R[1:]:
        if len(r)<6 or 'Yes' not in r[4:7]:continue
        j=next((i for i,c in enumerate(r) if re.fullmatch(r'V[A-Z][A-Z]{2}',c)),None);ic=r[j] if j else '';ia=next((c for c in r if re.fullmatch(r'[A-Z]{3}',c) and c!='AAI'),'');i0=next((i for i,c in enumerate(r) if re.search('Airport|Aerodrome|Airstrip',c)),1);n=r[i0]
        q=A.get(ic) or A.get(ia);kind=next((c for c in r[i0+1:] if re.search('International|Domestic|Customs|State|Private',c)),'')
        if n.startswith('Noida International'):xy=(77.61,28.17)
        elif n.startswith('Navi Mumbai'):xy=(73.07,18.99)
        elif q:xy=(float(q['longitude_deg']),float(q['latitude_deg']))
        else:miss.append((h,n,ic,ia));continue
        air.append((n,xy,kind,h))
print('airports',len(air),'missing',miss)
for n,xy,kind,h in air:
    ex={'Noida International Airport':'. Flights since June 2026','Navi Mumbai International Airport':'. Flights since December 2025'}.get(n,'')
    pin(AR,n,0,*xy,2 if 'International' in kind else 1,('International airport' if 'International' in kind else 'Customs airport' if 'Customs' in kind else 'Domestic airport' if 'Domestic' in kind else 'Airport run by the state or a company')+ex,14 if n.startswith('Noida International') else 7)
if not any('Bhogapuram' in p[1] or 'Alluri' in p[1] for p in P):pin(AR,'Alluri Sitarama Raju International Airport, Bhogapuram',0,83.50,18.03,2,'International airport for Visakhapatnam. Flights since August 2026',15,'ap-')
pin(AR,'Dholera International Airport',1,72.27,22.28,0,'Being built. No flights had been announced by November 2026',16,'ahmedabad');pin(AR,'Parandur airport for Chennai',2,79.75,12.93,0,'Second airport for Chennai, planned',7,'kancheepuram')
# power stations of 100 MW and more
Z=pickle.load(open('out/dv/pts.pkl','rb'));KN=dict(coal='Coal',hydro='Hydro',gas='Gas',solar='Solar',wind='Wind',oil='Oil',diesel='Diesel',waste='Waste');good=[]
for p in sorted(Z['P'],key=lambda p:-p['mw']):
    if not p['d'] or p['src']=='nuclear' or p['mw']<=0:continue
    s=p['src'].split(';')[0]
    if any(q['s']==s and math.dist(q['xy'],p['xy'])<.03 and abs(q['mw']-p['mw'])<.35*q['mw'] for q in good):continue
    good.append({**p,'s':s})
dm=collections.defaultdict(lambda:collections.Counter())
for p in good:
    if p['s'] in('coal','hydro','gas','oil','diesel'):dm[p['d']]['mw']+=p['mw']
nm=lambda n:re.sub(r'\s+',' ',re.sub(r'\b(Super )?Thermal Power (Station|Plant|Project)\b','thermal power station',n)).strip()
for p in good:
    if p['mw']<100:continue
    n=p['n'] if re.search('[A-Za-z]{3}',p['n']) and not re.search(r'[^\x00-\u024f–—’]',p['n']) else f"{KN.get(p['s'],'Power')} power station"
    pin(PW,nm(n),0,*p['xy'],p['mw'],f"{KN.get(p['s'],'Power')} power, {p['mw']:,.0f} MW",3)
for h,R in wt('dl8/Solar_power_in_India.txt'):
    if 'Major photo' in h:
        for r in R[1:]:
            m=re.search(r'@([^@]*)@',' '.join(r))
            if not m:continue
            q=re.findall(r'[\d.]+',m[1].split('E')[0]);v=[float(x) for x in q]
            if len(v)>=6:y,x=v[0]+v[1]/60+v[2]/3600,v[3]+v[4]/60+v[5]/3600
            elif len(v)==4:y,x=v[0]+v[1]/60,v[2]+v[3]/60
            elif len(v)==2:y,x=v
            else:continue
            i=next(i for i,c in enumerate(r) if '@' in c);w=f(r[i+1])
            if w<100 or not(66<x<98) or any(s[0]==PW and math.dist((s[3],s[4]),(x,y))<.08 and 'Solar' in s[7] for s in P):continue
            y0=(re.search(r'20\d\d',r[i+2]) or [''])[0];pin(PW,r[0],0,x,y,w,f'Solar power, {w:,.0f} MW'+(f', since {y0}' if y0 else ''),7)
# reactors
for n,x,y,w,b,pl,t,k in[('Tarapur',72.6583,19.8308,1400,0,0,'4 reactors','palghar'),('Rajasthan, Rawatbhata',75.6139,24.8722,1780,700,0,'6 reactors working. Unit 8 (700 MW) is almost ready','rj-'),('Kalpakkam (Madras)',80.1753,12.5575,440,500,1000,'2 reactors working. The 500 MW fast breeder reactor started its first chain reaction in April 2026; two more are planned','chengalpattu'),('Narora',78.4094,28.1572,440,0,0,'2 reactors','bulandshahr'),('Kakrapar',73.3508,21.2358,1840,0,0,'4 reactors, the two newest of 700 MW','gj-'),('Kaiga',74.4386,14.8647,880,0,1400,'4 reactors working. Units 5 and 6 (1,400 MW) are in preparation','uttara-kannada'),('Kudankulam',77.7128,8.1675,2000,4000,0,'2 reactors working. Units 3 and 4 were 81% built in February 2026 and are due in 2027; units 5 and 6 in 2030','tirunelveli'),('Gorakhpur, Haryana',75.6333,29.45,0,1400,1400,'Units 1 and 2 (1,400 MW) are being built and due in 2032. Units 3 and 4 are in preparation','fatehabad'),('Chutka',80.08,22.77,0,0,1400,'2 reactors of 700 MW in preparation','mp-'),('Mahi Banswara',74.55,23.55,0,0,2800,'4 reactors of 700 MW in preparation','banswara')]:
    P.append([NU,n+' nuclear power station',0 if w else 1 if b else 2,x,y,at(x,y),w or b or pl,(f'{w:,} MW working' if w else '')+((', ' if w else '')+f'{b:,} MW being built' if b else '')+((', ' if w or b else '')+f'{pl:,} MW planned' if pl else '')+'. '+t,5,[w,b,pl]])
    if k not in P[-1][5]:print('NUC?',n,P[-1][5])
    dm[P[-1][5]]['mw']+=w
print('nuclear',[sum(p[9][i] for p in P if p[0]==NU) for i in range(3)])
# chip plants
for n,st,x,y,t,k in[('Micron, Sanand',0,72.262,22.985,'Memory chip testing and packing, about ₹22,500 crore. Commercial production has started','ahmedabad'),('CG Semi, Sanand',0,72.30,23.0,'Chip packing plant of CG Power with Renesas and Stars, ₹7,600 crore. Commercial production has started','ahmedabad'),('Kaynes Semicon, Sanand',0,72.28,22.955,'Chip packing plant, ₹3,307 crore. Commercial production has started','ahmedabad'),('Tata Electronics and PSMC, Dholera',1,72.20,22.26,'India’s first large chip factory, ₹91,000 crore, planned for 50,000 wafers a month','ahmedabad'),('Tata Semiconductor, Jagiroad',1,92.19,26.12,'Chip packing plant, ₹27,000 crore, planned for 4.8 crore chips a day','morigaon'),('HCL and Foxconn, Jewar',1,77.56,28.19,'Display driver chips, ₹3,706 crore','gautam'),('SiCSem, Bhubaneswar',1,85.68,20.18,'Silicon carbide chips, planned for 60,000 wafers a year','khordha'),('3D Glass Solutions, Bhubaneswar',1,85.70,20.155,'Advanced packing on glass','khordha'),('CDIL, Mohali',1,76.72,30.71,'Expansion of a working plant for power chips, ₹117 crore','pb-'),('Crystal Matrix, Dholera',2,72.23,22.22,'Mini and micro LED displays. Approved in May 2026','ahmedabad'),('Suchi Semicon, Surat',2,72.96,21.07,'Chip packing for power electronics. Approved in May 2026','surat')]:pin(CH,n,st,x,y,0,t,4,k)
P.append([CH,'ASIP Technologies',1,None,None,'ap',0,'Chip packing plant, 9.6 crore units a year. The approval names the state but not the town',4])
for c,v in dict(gj=6,od=2).items():ST[c]['ch']=v
for c in('as','up','pb','ap'):ST[c]['ch']=1
ST['in']['ch']=12
# industrial corridor cities and textile parks
for n,st,x,y,t,k in[('Dholera industrial city',0,72.19,22.25,'920 sq km special investment region. Its first 22.5 sq km is ready for factories','ahmedabad'),('Shendra–Bidkin industrial city',0,75.42,19.72,'10,000 acres near Chhatrapati Sambhajinagar (Aurangabad)','mh-'),('Greater Noida industrial township',0,77.56,28.52,'747 acres','gautam'),('Vikram Udyogpuri, Ujjain',0,75.86,23.10,'1,100 acres','ujjain'),('Tumakuru industrial area',1,77.02,13.46,'Close to finished in February 2026','tumakuru'),('Krishnapatnam industrial area',1,80.02,14.23,'Close to finished in February 2026','nellore'),('Nangal Chaudhary freight hub',1,76.11,27.90,'886 acres for sorting and storing freight. Close to finished in 2026','mahendragarh'),('Dadri transport hub, Greater Noida',1,77.60,28.54,'Freight and passenger hub. Close to finished in 2026','gautam'),
 ('Khurpia',1,79.53,28.93,'1,002 acres, ₹1,265 crore, 75,057 jobs expected','udham'),('Rajpura–Patiala',1,76.60,30.48,'1,099 acres, ₹1,367 crore, 64,204 jobs expected','pb-'),('Hisar',1,75.75,29.18,'2,988 acres, ₹4,680 crore, 1.25 lakh jobs expected','hisar'),('Agra',1,78.08,27.10,'1,058 acres, ₹1,812 crore, 69,516 jobs expected','agra'),('Prayagraj',1,81.88,25.36,'352 acres, ₹658 crore, 17,700 jobs expected','prayagraj'),('Gaya',1,84.90,24.55,'1,670 acres, ₹1,339 crore, 1.09 lakh jobs expected','gaya'),('Dighi Port',1,73.08,18.27,'6,056 acres, ₹5,469 crore, 1.14 lakh jobs expected','raigad'),('Jodhpur–Pali–Marwar',1,73.12,25.98,'1,578 acres, ₹922 crore, 40,000 jobs expected','pali'),('Kopparthy',1,78.73,14.53,'2,596 acres, ₹2,137 crore, 54,500 jobs expected','ap-'),('Orvakal',1,78.17,15.68,'2,621 acres, ₹2,786 crore, 45,071 jobs expected','kurnool'),('Zaheerabad',1,77.62,17.65,'3,245 acres, ₹2,361 crore, 1.74 lakh jobs expected','sangareddy'),('Palakkad',1,76.76,10.79,'1,710 acres, ₹3,806 crore, 51,000 jobs expected','palakkad')]:pin(IN,n if 'industrial' in n or 'hub' in n or 'Udyog' in n else n+' industrial city',st,x,y,0,t+('. One of 12 cities approved in August 2024' if 'jobs expected' in t else ''),6,k)
for n,x,y,k in[('Virudhunagar',77.93,9.47,'virudhunagar'),('Warangal',79.70,17.86,'ts-'),('Navsari',72.87,20.90,'navsari'),('Kalaburagi',76.90,17.22,'kalaburagi'),('Dhar',75.22,22.93,'dhar'),('Lucknow',80.72,26.96,'up-'),('Amravati',77.86,21.03,'amravati')]:pin(IN,n+' textile park',1,x,y,0,'One of seven PM MITRA textile parks',8,k)
# mines
BAD=re.compile(r'coalfields?$|^TISCO|granite quarry|^magnesite|state mines|stone quarr|kudremukh|quarry$|^mines?$|brick',re.I)
def kindm(q):
    t=(q['r']+' '+q['n']).lower()
    for k,w in(('Lignite','lignite'),('Lignite','kapurdi'),('Coal','coal|colliery|ocp|open ?cast'),('Iron ore','iron'),('Bauxite','baux'),('Limestone','limestone|cement'),('Copper','copper'),('Zinc and lead','zinc|lead'),('Uranium','uranium'),('Manganese','mangan'),('Chromite','chrom'),('Gold','gold'),('China clay','clay'),('Marble','marble')):
        if re.search(w,t):return k
    return ''
seen=[]
for q in sorted(Z['Q'],key=lambda q:-q['a']):
    if not q['d'] or not q['n'] or q['a']<1 or BAD.search(q['n']) or re.search(r'[^\x00-\u024f–—’]',q['n']) or q['dis']:continue
    if any(n==q['n'] and math.dist(xy,q['xy'])<.12 for n,xy in seen):continue
    seen.append((q['n'],q['xy']));k=kindm(q);n=re.sub(r'\s*,.*$','',q['n']);n=re.sub(r'\bmines?\b','mine',n,flags=re.I) if not n.endswith('Mines') else n
    pin(MN,n,0,*q['xy'],q['a'],f"{k+' mine' if k else 'Mine'}, about {q['a']:.1f} sq km of ground",3)
for n,x,y,t in[('Jaduguda uranium mine',86.35,22.65,'India’s first uranium mine, working since 1967'),('Hutti gold mine',76.65,16.19,'Gold mine of the Karnataka government')]:pin(MN,n,0,x,y,1,t,7)
# district figures
LEN=pickle.load(open('out/dv/len.pkl','rb'));DS={};q=collections.defaultdict(collections.Counter)
for z in Z['Q']:
    if z['d'] and 'brick' not in z['n'].lower():q[z['d']]['mine']+=z['a'];q[z['d']]['coal']+=z['a'] if kindm(z) in('Coal','Lignite') else 0
for z in Z['I']:
    if z['d'] and 'brick' not in z['k'] and 'mine' not in z['k']:q[z['d']]['ind']+=z['a']
wt_=collections.Counter(d for d,_ in Z['W'] if d);ap=[(p[3],p[4]) for p in P if p[0]==AR and p[2]==0]
for i,g in zip(ID,G):
    L=LEN.get(i,{});c=g.centroid;d=min(math.hypot((x-c.x)*math.cos(math.radians(c.y)),y-c.y)*111.32 for x,y in ap)
    DS[i]=[round(L.get('n',0)),round(L.get('x',0)),round(L.get('nu',0)+L.get('xu',0)),round(L.get('r',0)),round(L.get('ru',0)+L.get('mu',0)),round(L.get('m',0)),round(dm[i]['mw']),round(q[i]['mine'],1),round(q[i]['coal'],1),round(q[i]['ind'],1),wt_.get(i,0),round(d)]
P.sort(key=lambda p:(p[0],p[2],-(p[6] or 0)))
# expressways as a list
X=[];T=wt('dl8/Expressways_of_India.txt');ab=lambda s:[cod({'Andra Pradesh':'Andhra Pradesh','Jammu and Kashmir':'Jammu & Kashmir'}.get(w.strip(),w.strip())) for w in re.split(r',| and ',s) if w.strip()]
for i,st in((1,0),(2,1)):
    for r in T[i][1][1:]:
        if r[0].startswith('Total') or len(r)<5:continue
        km=[f(c) for c in r if re.search(r'\d\s*km',c)];loc=next((c for c in r[1:] if any(z in c for z in list(SN.values())+['Delhi NCR','Andra','Jammu'])and 'district' not in c and '–' not in c),'')
        S0=[c for c in (['dl','hr','up'] if 'Delhi NCR' in loc else ab(loc)) if c];yr=[x for c in r[-2:] for x in re.findall(r'20\d\d',c)]
        nme=re.sub(r'\s*Expressway$','',re.sub(r' - |-','–',r[0])).strip();X.append([nme+' expressway' if 'Corridor' not in nme and 'Road' not in nme else nme,st,km[0] if km else 0,(km[1] if st==0 and len(km)>1 else 0),yr[-1] if yr else '',S0])
        if not S0:print('expr?',r[0],loc)
for r in T[8][1][1:]:
    km=[f(c) for c in r if re.search(r'\d\s*km',c)]
    if r[0].startswith('Total') or not km:continue
    loc=r[3];S0=[c for c in(['dl','up'] if 'NCR' in loc else ab(loc)) if c];yr=re.findall(r'(?:19|20)\d\d',r[-1]);S0=S0 or (['mh'] if 'Mumbai' in r[0] else ['up']);nme=re.sub(r'\s*Expressway$','',re.sub(r' - |-','–',r[0]));X.append([nme+('' if re.search('Road|Freeway|Corridor|Flyway',nme) else ' expressway'),0,km[0],km[0],yr[-1] if yr else '',S0])
print('expressways',len(X),[x for x in X if not x[5]])
_k={}
for p in sorted(P,key=lambda p:-(p[6] or 0)):
    k=(p[0],re.sub(r'[^a-z0-9]','',p[1].lower()),p[5])
    if k in _k:print('double',p[1],p[5]);continue
    _k[k]=p
P=[p for p in P if any(p is q for q in _k.values())]
O=dict(s=S,st={k:v for k,v in ST.items()},d=DS,p=P,x=X);j=json.dumps(O,ensure_ascii=False,separators=(',',':'));open('out/dev/dev.json','w').write(j)
print(len(j),collections.Counter((p[0],p[2]) for p in P),len(DS));print(ST['gj'],ST['in'],ST['ts'],ST['jk'],sep='\n')
