# today's assembly seat -> its state on 26 January 1950
import json,sys,collections
B='./';sys.path.insert(0,B)
BYD={
 'gj':({'KU':['Kutch'],'SA':['Amreli','Bhavnagar','Botad','Devbhumi Dwarka','Gir Somnath','Jamnagar','Junagadh','Morbi','Porbandar','Rajkot','Surendranagar']},'BO'),
 'mh':({'HY':['Chhatrapati Sambhajinagar (Aurangabad)','Beed','Dharashiv (Osmanabad)','Hingoli','Jalna','Latur','Nanded','Parbhani'],'CP':['Akola','Amravati','Bhandara','Buldhana','Chandrapur','Gadchiroli','Gondia','Nagpur','Wardha','Washim','Yavatmal']},'BO'),
 'ka':({'BO':['Bagalkot','Belagavi','Dharwad','Gadag','Haveri','Uttara Kannada','Vijayapura'],'HY':['Bidar','Kalaburagi','Yadgir','Koppal','Raichur'],'MA':['Ballari','Vijayanagar','Dakshina Kannada','Udupi'],'CO':['Kodagu']},'MY'),
 'mp':({'BH':['Bhopal','Raisen','Sehore'],'VP':['Anuppur','Chhatarpur','Datia','Niwari','Panna','Rewa','Satna','Shahdol','Sidhi','Singrauli','Tikamgarh','Umaria'],'CP':['Balaghat','Betul','Burhanpur','Chhindwara','Damoh','Dindori','Harda','Jabalpur','Katni','Khandwa (East Nimar)','Mandla','Narmadapuram (Hoshangabad)','Narsimhapur','Sagar','Seoni']},'MB'),
 'cg':({},'CP'),'rj':({'AJ':['Ajmer']},'RJ'),
 'pb':({'PE':['Barnala','Bathinda','Faridkot','Fatehgarh Sahib','Kapurthala','Malerkotla','Mansa','Patiala','Sangrur']},'PU'),
 'hr':({'PE':['Charki Dadri','Jind','Mahendragarh']},'PU'),
 'hp':({'PU':['Kangra','Hamirpur','Una','Kullu','Lahaul and Spiti'],'BI':['Bilaspur']},'HP'),
 'tn':({'TC':['Kanniyakumari']},'MA'),'kl':({'MA':['Kasaragod','Kannur','Wayanad','Kozhikode','Malappuram','Palakkad']},'TC'),
 'ap':({},'MA'),'ts':({},'HY'),'br':({},'BR'),'jh':({},'BR'),'wb':({'BR':['Purulia']},'WB'),'od':({},'OR'),'up':({},'UP'),'uk':({},'UP'),
 'as':({},'AS'),'ml':({},'AS'),'nl':({},'AS'),'mz':({},'AS'),'ar':({},'AS'),'mn':({},'MN'),'tr':({},'TR'),'jk':({},'JK'),'dl':({},'DL'),'sk':({},'SK'),'ga':({},'PT'),'py':({},'FR')}
BYS={'gj':{'BO':['Amreli','Dhari','Kodinar']},'mh':{'HY':['Rajura']},'ka':{'MA':['Kollegal','Hanur']},'mp':{'RJ':['Sironj'],'MB':['Bhander']},'rj':{'RJ':['Kishangarh']},'pb':{'PE':['Dera Bassi','Payal']},'hr':{'PE':['Kalayat']},
 'hp':{'PU':['Shimla'],'PE':['Nalagarh','Doon']},'kl':{'TC':['Chittur','Nemmara'],'MA':['Guruvayoor','Nattika','Kaipamangalam']},'ts':{'MA':['Bhadrachalam']},'wb':{'FR':['Chandannagar'],'BR':['Chopra','Islampur','Goalpokhar','Chakulia','Karandighi']}}
NAME={'AS':'Assam','BR':'Bihar','BO':'Bombay','CP':'Madhya Pradesh','MA':'Madras','OR':'Orissa','PU':'Punjab','UP':'Uttar Pradesh','WB':'West Bengal','HY':'Hyderabad','JK':'Jammu and Kashmir','MB':'Madhya Bharat','MY':'Mysore','PE':'PEPSU','RJ':'Rajasthan','SA':'Sourastra','TC':'Travancore Cochin','AJ':'Ajmer','BH':'Bhopal','BI':'Bilaspur','CO':'Coorg','DL':'Delhi','HP':'Himachal Pradesh','KU':'Kutch','MN':'Manipur','TR':'Tripura','VP':'Vindhya Pradesh'}
def seats():
    t=json.load(open(B+'re13/data/seats.json'));o={}
    for g in t['objects']['ac']['geometries']:
        p=g['properties'];s=p['i'].split('-')[0];T,d=BYD[s];c=next((k for k,v in T.items() if p['d'] in v),d)
        for k,v in BYS.get(s,{}).items():
            if p['n'] in v:c=k
        o[p['i']]=(c,p['n'],p['d'])
    return o
if __name__=='__main__':
    sys.argv=['x',B];import pk
    o=seats();S='./site/data/';used=collections.defaultdict(set)
    for s in BYD:
        for d in {v[2] for i,v in o.items() if i.startswith(s+'-')}:used[s].add(d)
        miss=[x for v in BYD[s][0].values() for x in v if x not in used[s]]+[x for v in BYS.get(s,{}).values() for x in v if not any(q[1]==x for i,q in o.items() if i.startswith(s+'-'))]
        if miss:print('not found',s,miss)
    ok=bad=0;B2=[]
    for s in BYD:
        try:R=pk.load(S+s+'.json')
        except Exception:continue
        for r in R:
            i=f'{s}-{r[0]}'
            if i not in o:continue
            for e in r[2]:
                y=e[0]
                if not e[5] or y>1955 or y<1951:continue
                c=o[i][0];w=NAME.get(c)
                if y>=1953 and s=='ap':continue
                if e[5]==w:ok+=1
                else:bad+=1;B2.append((i,o[i][1],o[i][2],c,y,e[5],e[4],'kind',e[3]))
    print('agree',ok,'differ',bad)
    for b in B2:print(*b)
    print(collections.Counter(v[0] for v in o.values()))
