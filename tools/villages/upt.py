# Uttar Pradesh towns 2023: chairs of the municipal boards and town panchayats, joined to the towns of the map -> out/upt.pkl
import re,collections,pickle,gzip,json,struct,sys,os
B=sys.argv[1];sys.path.insert(0,B);import ro,link
from rapidfuzz import fuzz
import v1;r=ro.Ro();r.D=pickle.load(open(B+'/out/rod.pkl','rb'));r.dev=v1.rom
f=lambda s:link.k(r(s))
TW=collections.defaultdict(list)
for x in os.listdir(B+'/out/w9'):
  if not x.startswith('up-'): continue
  b=gzip.open(B+'/out/w9/'+x).read();n=struct.unpack('<I',b[:4])[0];d=json.loads(b[4:4+n])['d']
  for u in d['u']: TW[d['n']].append((u['n'],u['k']))
I=[]
for g,k in(('palika',1),('pancht',0)):
  h=open(f'{B}/dl3/{g}.html',encoding='utf8').read();I+=[(a.strip(),b.strip('[] '),p.strip(),k) for a,b,p in re.findall(r'<h4[^>]*>([^<]*)</h4>\s*<div class="winnername">([^<]*)</div>\s*<span class="partyname\s*([^"]*)"',h)]
print(collections.Counter(k for v in TW.values() for _,k in v),len(TW))
OV={'एटा':'Etah','बरेली':'Bareilly','इटावास':'Etawah'}
EX={'सण्डीला':'Sandila','साँडी':'Sandi','लोनी':'Loni','उरई':'Orai','आंवला':'Aonla','बिसवां':'Biswan','मऊ':'Mau','सहसपुर':'Sahaspur','साहनपुर':'Sahanpur','कायमगंज':'Kaimganj','करहल':'Karhal'}
NO={('रामगंज','Raniganj'),('भटनी','Bhatpar Rani'),('कायमगंज','Kamalganj'),('बैतालपुर','Bariarpur'),('बढापुर','Dhampur'),('राजपुर','Derapur'),('करहल','Kuraoali')}
OLD={'Prayagraj':['Allahabad'],'Ayodhya':['Faizabad'],'Shravasti':['Shrawasti'],'Kheri':['Lakhimpur','Lakhimpur Kheri'],'Bhadohi':['Sant Ravidas Nagar'],'Sant Ravidas Nagar':['Bhadohi'],'Siddharthnagar':['Siddharth Nagar'],'Kushinagar':['Kushi Nagar']}
sim=lambda a,b:max(fuzz.ratio(a,b),fuzz.ratio(re.sub('[aeiou]','',a),re.sub('[aeiou]','',b))-4 if len(b)>4 else 0)
P={'bjp':'BJP','sp':'SP','bsp':'BSP','cong':'INC','oth':'OTH'};DM={}
for a in {x[0] for x in I}:
  s=sorted(((max(fuzz.ratio(f(a),link.k(z)) for z in [t]+OLD.get(t,[])),t) for t in TW),reverse=True);DM[a]=OV.get(a,s[0][1])
  if s[0][0]<85: print(a,r(a),s[:2])
O={};C=[]
for i,(a,t,p,k) in enumerate(I):
  for n,kk in TW[DM[a]]:
    if kk!=k or (t,n) in NO: continue
    s=100 if EX.get(t)==n else sim(f(t),link.k(n));C.append((s,i,DM[a],n))
C.sort(reverse=True);done=set()
for s,i,d,n in C:
  if s<82 and not(s>=74 and s-max([z[0] for z in C if (z[1]==i or z[2:]==(d,n)) and z!=(s,i,d,n)]+[0])>=14) or i in done or (d,n) in O: continue
  O[d,n]=P[I[i][2]];done.add(i)
print(len(O),'of',len(I),[(DM[I[i][0]],r(I[i][1])) for i in range(len(I)) if i not in done][:60]);print([(I[i][1],n,round(s)) for s,i,d,n in C if O.get((d,n)) and 74<=s<84][:40]);print(collections.Counter(O.values()),'UNMATCHED ON MAP',[(d,n) for d,v in TW.items() for n,k in v if k<2 and (d,n) not in O][:60]);pickle.dump(O,open(B+'/out/upt.pkl','wb'))
