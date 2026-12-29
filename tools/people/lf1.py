import json,re,sys,csv,collections
sys.path.insert(0,'tools/people')
import dm
B=dm.B;f=lambda v:float(re.sub(r'[^\d.\-]','',v)) if v and re.search(r'\d',v) else None
OV={('cg','Balodabazar Bhatapara'):'d-cg-baloda-bazar',('cg','Janjgir'):'d-cg-janjgir-champa',('ka','Bengaluru'):'d-ka-bengaluru-urban',('ts','Kumuram Bheem'):'d-ts-kumuram-bheem-asifabad',('up','Amroha/ Jyotiba Phule Nagar'):'d-up-amroha',('up','Ayodhya/ Faizabad'):'d-up-ayodhya',('up','Bhadohi/ Sant Ravidas Nagar'):'d-up-bhadohi',('up','Prayagraj/ Allahabad'):'d-up-prayagraj',('mp','Narsinghpur'):'d-mp-narsimhapur',('ap','Ananthapuramu'):'d-ap-anantapur',('ap','Konaseema'):'d-ap-dr-b-r-ambedkar-konaseema',('ar','East Siang & Siang'):'d-ar-east-siang',('od','Baleswar'):'d-od-balasore',('od','Baudh'):'d-od-boudh',('sk','East Sikkim'):'d-sk-gangtok',('sk','North Sikkim'):'d-sk-mangan',('sk','South Sikkim'):'d-sk-namchi',('sk','West Sikkim'):'d-sk-gyalshing',('ka','Bengaluru Urban'):'d-ka-bengaluru-urban',('an','North & Middle Andaman'):'d-an-north-and-middle-andaman',**{('dl',a+' Delhi'):'d-dl-'+a.lower() for a in('Central','East','North','West','South','North-East','North-West','South-East','South-West')},('ap','SPSR Nellore'):'d-ap-sri-potti-sriramulu-nellore',('as','Kamrup Metro'):'d-as-kamrup-metropolitan',('dn','Dadra & Nagar Haveli And Daman & Diu'):'d-dn-dadra-and-nagar-haveli',('jh','Purbi Singhbum'):'d-jh-east-singhbhum',('mz','Saiha'):'d-mz-siaha',('wb','North Twenty Four Parganas'):'d-wb-north-parganas',('wb','South Twenty Four Parganas'):'d-wb-south-parganas',('mh','Mumbai Suburban'):'',('wb','Barddhaman'):'',('ts','Warangal'):'',('ts','Warangal Rural'):'d-ts-warangal'}
if __name__=='__main__':
    M=json.load(open(B+'mpi.json'));L=[]
    for s,R in M.items():
        c=dm.st(s.replace('Headcount Ratio Headcount Ratio ','').replace('District ','').replace('Dadra & Nagar Haveli & Daman & Diu','dnhanddd'))
        if not c:print('state?',s)
        for j,r in enumerate(R):
            n=r[0]
            if c=='br':n=re.sub(r'\s*Metropolitan\s*|Morigaon\s*','',n)
            if c=='wb' and not n:n='Paschim Medinipur' if R[j-1][0]=='Paschim Bardhaman' else 'Purba Medinipur'
            n=n or {'cg':'Uttar Bastar Kanker','jh':'Purbi Singhbum','an':'North & Middle Andaman'}.get(c,'');r[0]=n;L.append((c,n))
    X=dm.match(L,OV);u=set(X.values());print('MPI no match:',[a for a in L if not X.get(a)]);print('ours without:',[i for i in dm.OUR if i not in u])
    F=json.load(open(B+'fsi.json'));L=[]
    for s,R in F.items():
        c=dm.st('dnhanddd' if 'Dadra' in s else s)
        if not c:print('state?',s)
        for r in R:
            n=re.sub(r'\*+|(?<=[a-z)])[HT]+\b|\bbased\b|\bby SoI\b','',r[0]).strip()
            if 'Total' not in n:L.append((c,n))
    print('---- forest');X=dm.match(L,OV);u=set(X.values());print('FSI no match:',[a for a in L if not X.get(a)]);print('ours without:',[i for i in dm.OUR if i not in u])
