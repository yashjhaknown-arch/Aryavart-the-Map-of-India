# district of every seat as on the district map today, with its name in the 2011 census where that was another
import json,pickle,collections
B='./';F='./site/data/seats.json';T=json.load(open(F));D=pickle.load(open(B+'out12/dnow.pkl','rb'))
D.update({'mn-5':('Imphal East',None),'nl-13':('Zunheboto',None),'jh-20':('Hazaribagh',None),'jh-77':('Palamu',None)})
SP={'Purba Champaran','Pashchim Champaran','Kaimur (bhabua)','Saran (chhapra)','Uttar Bastar Kanker','Dohad','The Dangs','Kachchh','Mahesana','Lahul & Spiti','Purbi Singhbhum','Pashchimi Singhbhum','Punch','Shupiyan','Bid','Saiha','Baleshwar','Bauda','Debagarh','Muktsar','Dhaulpur','East','West','North','South','Garhwal','Kheri','Koch Bihar','Hugli','Haora','Y.s.r.|YSR Kadapa','Karimganj','Raigarh|Raigad','Ahmadnagar','Aurangabad','Osmanabad','Hoshangabad','East Nimar','West Nimar','Ramanagara','Dakshin Bastar Dantewada|Dantewada','Sahibzada Ajit Singh Nagar'}
NI={'Y.s.r.':'YSR Kadapa','Sant Ravi Das Nagar(bhadohi)':'Sant Ravidas Nagar','Jyotiba Phule Nagar':'Jyotiba Phule Nagar','Sabar Kantha':'Sabarkantha','Panch Mahals':'Panchmahal','Mahbubnagar':'Mahabubnagar','Darjiling':'Darjeeling','Kodarma':'Koderma','Dakshin Bastar Dantewada':'Dantewada','Barddhaman':'Bardhaman'}
OLD={g['properties']['i']:g['properties'].get('d') for g in json.load(open(B+'bak12/data/seats.json'))['objects']['ac']['geometries']}
for i in list(D):
    if i[:3]=='dl-':D[i]=('North East' if i=='dl-68' else OLD[i],None)
n=c=0;same=collections.Counter()
for g in T['objects']['ac']['geometries']:
    p=g['properties'];p.pop('o',None)
    if p['i'] not in D:continue
    a,b=D[p['i']];a=a or p['d']
    if a!=p['d']:c+=1
    p['d']=a
    if b and not(b in SP or f'{b}|{a}' in SP):
        b=NI.get(b,b)
        if b!=a:p['o']=b;n+=1;same[b]+=1
json.dump(T,open(F,'w'),ensure_ascii=False,separators=(',',':'));print('names changed',c,'with another name in 2011',n,sorted(same))
L={g['properties']['n'] for g in json.load(open('./site/data/local.json'))['objects']['d']['geometries']};print('not on the district map',collections.Counter(p['properties']['d'] for p in T['objects']['ac']['geometries'] if p['properties'].get('d') not in L))
