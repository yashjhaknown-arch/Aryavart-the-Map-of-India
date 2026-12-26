# corrections to the development data, each with its source
import json,shutil
B='./';d=json.load(open(B+'bak14b/data/dev.json'));P=d['p'];S=d['s']
def one(n):
    a=[p for p in P if p[1]==n];assert len(a)==1,(n,len(a));return a[0]
def src(t,u):S.append([t,u]);return len(S)-1
# the old Visakhapatnam airport stood in the list without a name; its flights moved to Bhogapuram on 17 August 2026
a=[p for p in P if not p[1].strip()];assert len(a)==1 and a[0][5]=='d-ap-visakhapatnam';P.remove(a[0])
p=one('Alluri Sitarama Raju International Airport');p[7]='International airport for Visakhapatnam, at Bhogapuram. All its flights moved here on 17 August 2026';p[8]=15
p=one('Ramayapatnam Port');p[7]='About 80% built in 2026'
q=src('Two more chip plants start production: Prime Minister’s Office, 17 September 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2311726&lang=1&reg=48')
p=one('CDIL, Mohali');p[2]=0;p[7]='Power chips and other single devices. Expansion of a working plant, ₹117 crore. Commercial production was started on 17 September 2026';p[8]=q
p=one('Suchi Semicon, Surat');p[2]=0;p[7]='Chip packing for power electronics, approved in May 2026. Commercial production was started on 17 September 2026';p[8]=q
for n in('Micron, Sanand','CG Semi, Sanand','Kaynes Semicon, Sanand'):assert one(n)[7].endswith('Commercial production has started')
p=one('Rajasthan, Rawatbhata nuclear power station');assert 'almost ready' in p[7];p[7]=p[7].replace('Unit 8 (700 MW) is almost ready','Unit 8 (700 MW) was expected in 2026')
p=one('Dholera International Airport');assert S[p[8]][0].startswith('Dholera airport: Dholera Master');S[p[8]]=['Dholera airport: All India Radio News, July 2026','https://newsonair.gov.in/gujarat-dholera-international-airport-to-be-operational-within-three-months-union-civil-aviation-minister/'];p[7]='Being built. 80% done in July 2026, when the aviation minister said flights would start within three months'
p=one('Dholera industrial city');p[7]='920 sq km special investment region. The first 22.5 sq km was almost complete in February 2026, with its main roads, pipes and power lines in place'
for n in('Shendra–Bidkin industrial city','Greater Noida industrial township','Vikram Udyogpuri, Ujjain'):one(n)[7]+='. On the government’s list of completed projects, February 2026'
for n in('Tumakuru industrial area','Krishnapatnam industrial area'):assert one(n)[7]=='Close to finished in February 2026'
one('Shendra–Bidkin industrial city')[8]=src('Industrial cities: Ministry of Commerce and Industry, August 2024','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2050136')
tr=' '.join(open(B+'dl8/pib/2257374.txt').read().split());assert '886 acres' in tr
one('Nangal Chaudhary freight hub')[8]=src('Freight hub at Nangal Chaudhary: Ministry of Commerce and Industry, May 2026','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2257374')
S[4]=['Chip plants: Government of India releases, August 2025 to September 2026',S[4][1]]
q=src('Vadhavan and Great Nicobar ports: the shipping minister, reported by Maritime Gateway, February 2025','https://www.maritimegateway.com/phase-one-of-vadhavan-and-ictp-to-become-operational-by-2029')
p=one('Vadhavan Port');p[7]='₹76,220 crore offshore port. The foundation stone was laid in August 2024, and the government’s aim is to open the first stage in 2029';p[8]=q
p=one('Galathea Bay container port');p[7]='₹44,000 crore port on Great Nicobar, named the 13th major port in 2024. The government’s aim is to open the first stage in 2029';p[8]=q
print(len(P),len(S));json.dump(d,open(B+'dev15.json','w'),ensure_ascii=False,separators=(',',':'))
