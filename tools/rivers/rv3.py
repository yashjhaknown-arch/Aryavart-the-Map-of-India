# names, order of size, dams on each river, and pieces by district
import pickle,numpy as np,shapely,json,sys,re,collections as C
B='./';sys.path.insert(0,B+'rv')
from geo import layer
O=pickle.load(open(B+'rv/stems2.pkl','rb'))
PP,G=layer('./site/data/local.json','d');ID=[p['i'] for p in PP];TR=shapely.STRtree(G)
DK=list(json.load(open('./site/data/dev.json'))['d']);DX={k:i for i,k in enumerate(DK)};assert set(ID)==set(DK)
NAME={'Sone':'Son','Satluj':'Sutlej','Dihang/Siang':'Siang','Lohit/ Tellu':'Lohit','Kolab/ Sabari':'Sabari','Sharda / Chauka':'Sharda','Hagari Or Vedavati':'Vedavati','Kasai / Kangsabati':'Kangsabati','Banganga or Utan':'Banganga','Barak or Ahu or Turuong':'Barak','Barak or Tuiong':'Barak','Kaladan/Boinu/Tuipui':'Kaladan','Arind/Rind':'Rind','Sipra Or Kshipra':'Shipra','Utangan Or Gambhir':'Gambhir','Sahibi / Sabi':'Sahibi','Karwan / Jhirna Nadi':'Karwan','Choti Sarju':'Chhoti Sarju','Sarju Or Suheli':'Suheli','Imphal/Manipur':'Manipur','Jadukata/Kynshi/Kynshiang':'Kynshi','Sileru/Machukund':'Machkund','Bharathapuzha/Ponnani':'Bharathappuzha','Paralkot/Kotri':'Kotri','Ruparel / Barah':'Ruparel','Hemavathi':'Hemavathi','Malprabha':'Malaprabha','Dri/ Dibang':'Dibang','Beki/Mora Manas':'Beki','Pranhitha':'Pranhita','Pamba Ar':'Pamba','Noyil':'Noyyal','Tambraparni/Paralayar':'Tambraparni','Dihang':'Siang','Manu':'Manu','Gumti':'Gomati (Tripura)','Koel':'South Koel','Vellar/Vasista':'Vellar'}
def nm(s):
    s=re.sub(r'\s+',' ',s).strip()
    if s in NAME:return NAME[s]
    t=re.split(r'\s*/\s*| [Oo]r ',s)[0];t=re.sub(r' (R|N|River|Rvier|Nadi)$','',t).strip();return NAME.get(t,t[:1].upper()+t[1:])
REV={('Burhi Gandak',391),('Sot',255),('Ravi',232),('Tawa',175),('Jaldhaka',169),('Tawi',167),('Kamla',139),('Gumti',122),('Jadukata/Kynshi/Kynshiang',121),('Manu',118),('Khowai',112),('Dibang',103),('Baghmati Nala',100),('Krishnai',99),('Champamati',99),('Feni',95),('Manas',94),('Kamla Balan',90),('Arasalar',81)}
big={'Ganga','Yamuna','Brahmaputra','Godavari','Krishna','Narmada','Mahanadi','Cauvery','Tapi','Indus','Chambal','Son','Ghaghara','Sutlej','Kosi','Gandak','Betwa','Tungabhadra','Bhima','Damodar','Brahmani','Mahi','Sabarmati','Luni','Pennar','Chenab','Beas','Ravi','Jhelum','Teesta','Siang','Lohit','Subansiri','Wainganga','Wardha','Indravati','Sharda','Ramganga','Ken','Subarnarekha','Baitarani','Palar','Vaigai','Periyar','Hooghly','Bhagirathi','Alaknanda','Barak','Manjra','Sabari','Banas','Gomati','Shyok','Pranhita','Tons','Sind','Parbati','Penganga','Hasdeo','Seonath','Ponnaiyar','Dhansiri','Kabini','Bhavani','Amaravati','Sankh','South Koel','Purna','Girna','Kali Sindh','Vamsadhara','Nagavali','Musi','Malaprabha','Ghatprabha','Kaveri','Machkund','Kopili','Vedavati'}
def km(p):
    if len(p)<2:return 0
    d=np.radians(np.diff(p,axis=0));m=np.radians((p[1:,1]+p[:-1,1])/2);return float((6371*np.hypot(d[:,0]*np.cos(m),d[:,1])).sum())
W=[];seen=C.Counter()
for o in O:
    if (o['n'],round(o['km'])) in REV:o['p']=o['p'][::-1];o['d']=o['d'][::-1];o['end']=o['end'][::-1]
    n=nm(o['n'])
    if not n or n.lower() in('local nallah','local nalla') :continue
    o['nm']=n;t=3
    if n in big and o['km']>=90:t=1
    elif o['km']>=135 or (o['maj'] and o['km']>=60):t=2
    elif o['maj'] and o['km']>=20:t=2 if n in big else 3
    elif o['km']<45:continue
    o['t']=t;W.append(o)
print(C.Counter(o['t'] for o in W))
dup=C.Counter(o['nm'] for o in W if o['t']==1);print('same name in tier 1',[(k,[(round(o['km']),ID and o['d'][0]) for o in W if o['t']==1 and o['nm']==k]) for k,v in dup.items() if v>1])
print('missing',big-set(o['nm'] for o in W if o['t']==1))
pickle.dump(W,open(B+'rv/W.pkl','wb'))
