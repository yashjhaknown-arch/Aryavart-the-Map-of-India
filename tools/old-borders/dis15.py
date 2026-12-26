# dis15.py [states] : the seats before 2008 kept to the districts of their time.  today's district -> district(s) of 1976; an old seat belongs to one of them (numbers run district by district);
# ground on the wrong side of such a border goes to the nearest old seat of its own district.   out12/old/<st>_o.pkl -> itself (copy before in out12/old/bal/<st>_d.npz)
import pickle,sys,os,json,collections,time,numpy as np,scipy.ndimage as nd
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
from old3 import CODE
from same12 import same
from oldperm import voters
def T(s):
    out={}
    for x in s.split(';'):
        if not x.strip():continue
        a,b=x.split('=');b=tuple(q.strip() for q in b.split('+'))
        for q in a.split(','):out[q.strip()]=b
    return out
DP=dict(
as_=T('Kokrajhar,Chirang,Dhubri,South Salmara Mancachar,Goalpara,Bongaigaon=Goalpara;Barpeta,Bajali,Baksa,Nalbari,Kamrup,Kamrup Metropolitan=Kamrup;Darrang,Udalguri,Sonitpur,Biswanath=Darrang;Nagaon,Morigaon,Hojai=Nagaon;Golaghat,Jorhat,Majuli,Sivasagar,Charaideo=Sibsagar;Lakhimpur,Dhemaji=Lakhimpur;Dibrugarh,Tinsukia=Dibrugarh;Cachar,Hailakandi,Sribhumi (Karimganj)=Cachar;Karbi Anglong,West Karbi Anglong,Dima Hasao=Hills'),
br=T('Bhojpur,Buxar=Bhojpur;Rohtas,Kaimur=Rohtas;Gaya,Jehanabad,Arwal=Gaya;Sitamarhi,Sheohar=Sitamarhi;Saharsa,Supaul,Madhepura=Saharsa;Purnia,Araria,Kishanganj=Purnia;Munger,Jamui,Khagaria,Lakhisarai,Sheikhpura=Munger;Bhagalpur,Banka=Bhagalpur'),
gj=T('Jamnagar,Devbhumi Dwarka=Jamnagar;Rajkot,Morbi=Rajkot;Junagadh,Gir Somnath,Porbandar=Junagadh;Bhavnagar,Botad=Bhavnagar;Patan=Mehsana;Mehsana=Mehsana;Gandhinagar=Gandhinagar+Mehsana+Ahmedabad;Kheda,Anand=Kheda;Sabarkantha,Aravalli=Sabarkantha;Mahisagar=Panchmahal+Kheda;Dahod,Panchmahal=Panchmahal;Chhota Udepur,Vadodara=Vadodara;Narmada=Bharuch+Vadodara;Tapi,Surat=Surat;Navsari,Valsad=Valsad+Dangs;Dangs=Valsad+Dangs'),
hr=T('Ambala,Yamunanagar,Panchkula=Ambala;Kurukshetra,Kaithal=Kurukshetra;Karnal,Panipat=Karnal;Rohtak,Jhajjar=Rohtak;Hisar,Fatehabad=Hisar;Bhiwani,Charki Dadri=Bhiwani;Gurugram,Faridabad,Nuh,Palwal=Gurgaon;Mahendragarh,Rewari=Mahendragarh'),
hp={},uk={},
jk=T('Baramula,Bandipora=Baramula;Srinagar,Ganderbal=Srinagar;Pulwama,Shopian=Pulwama;Anantnag,Kulgam=Anantnag;Doda,Kishtwar=Doda;Ramban=Doda+Udhampur;Udhampur=Udhampur;Reasi=Udhampur;Samba=Jammu+Kathua'),
ka=T('Vijayapura,Bagalkot=Bijapur;Ballari=Bellary;Vijayanagar=Bellary+Chitradurga;Bengaluru Urban,Bengaluru Rural,Ramanagara (Bengaluru South)=Bangalore;Kolar,Chikkaballapura=Kolar;Davanagere=Chitradurga+Shivamogga+Bellary;Dharwad,Gadag,Haveri=Dharwad;Raichur,Koppal=Raichur;Kalaburagi,Yadgir=Gulbarga;Udupi,Dakshina Kannada=South Kanara;Mysuru,Chamarajanagara=Mysore'),
kl=T('Kannur,Kasaragod=Kannur;Wayanad=Kannur+Kozhikode;Pathanamthitta=Kollam+Alappuzha'),
mp=T('Morena,Sheopur=Morena;Guna,Ashoknagar=Guna;Shahdol,Anuppur,Umaria=Shahdol;Sidhi,Singrauli=Sidhi;Mandsaur,Neemuch=Mandsaur;Jhabua,Alirajpur=Jhabua;Khargone (West Nimar),Barwani=West Nimar;Khandwa (East Nimar),Burhanpur=East Nimar;Narmadapuram (Hoshangabad),Harda=Hoshangabad;Jabalpur,Katni=Jabalpur;Mandla,Dindori=Mandla;Shajapur,Agar Malwa=Shajapur;Tikamgarh,Niwari=Tikamgarh'),
cg=T('Balod,Bemetara,Durg=Durg;Baloda Bazar,Dhamtari,Gariaband,Mahasamund,Raipur=Raipur;Balrampur,Surajpur,Surguja,Koriya=Surguja;Bastar,Bijapur,Dantewada,Kanker,Kondagaon,Narayanpur,Sukma=Bastar;Bilaspur,Gaurela-Pendra-Marwahi,Janjgir-Champa,Korba,Mungeli=Bilaspur;Jashpur,Raigarh=Raigarh;Kabirdham=Rajnandgaon+Bilaspur'),
mh=T('Mumbai,Mumbai Suburban=Bombay;Thane,Palghar=Thane;Ratnagiri,Sindhudurg=Ratnagiri;Dhule,Nandurbar=Dhule;Chhatrapati Sambhajinagar (Aurangabad)=Aurangabad;Jalna=Aurangabad+Parbhani;Parbhani,Hingoli=Parbhani;Dharashiv (Osmanabad)=Osmanabad;Latur=Osmanabad+Beed;Beed=Beed;Akola,Washim=Akola;Bhandara,Gondia=Bhandara;Chandrapur,Gadchiroli=Chandrapur'),
ml=T('East Garo Hills,North Garo Hills,South Garo Hills,South West Garo Hills,West Garo Hills=Garo;East Khasi Hills,Eastern West Khasi Hills,Ri Bhoi,South West Khasi Hills,West Khasi Hills=Khasi;East Jaintia Hills,West Jaintia Hills=Jaintia'),
od=T('Dhenkanal,Angul=Dhenkanal;Sambalpur,Bargarh,Jharsuguda,Deogarh=Sambalpur;Balasore,Bhadrak=Balasore;Boudh,Kandhamal=Phulbani;Ganjam,Gajapati=Ganjam;Cuttack,Jagatsinghapur,Jajpur,Kendrapara=Cuttack;Puri,Khordha,Nayagarh=Puri;Koraput,Malkangiri,Nabarangpur,Rayagada=Koraput;Kalahandi,Nuapada=Kalahandi;Balangir,Subarnapur=Bolangir'),
pb=T('Gurdaspur,Pathankot=Gurdaspur;Amritsar,Tarn Taran=Amritsar;Shahid Bhagat Singh Nagar=Jalandhar+Hoshiarpur;Sahibzada Ajit Singh Nagar (Mohali)=Rupnagar+Patiala;Fatehgarh Sahib=Patiala+Ludhiana+Rupnagar;Patiala=Patiala;Firozpur,Fazilka=Firozpur;Moga=Faridkot+Firozpur+Ludhiana;Faridkot=Faridkot+Bathinda;Sri Muktsar Sahib=Faridkot+Firozpur+Bathinda;Bathinda,Mansa=Bathinda;Sangrur=Sangrur;Barnala=Sangrur;Malerkotla=Sangrur+Ludhiana+Patiala'),
rj=T('Kota,Baran=Kota;Dausa=Jaipur+Sawai Madhopur;Bharatpur,Dholpur=Bharatpur;Sri Ganganagar,Hanumangarh=Ganganagar;Sawai Madhopur,Karauli=Sawai Madhopur;Udaipur,Rajsamand=Udaipur;Pratapgarh=Chittorgarh+Udaipur+Banswara'),
tn=T('Chennai=Chennai+Chingleput;Thiruvallur,Kancheepuram,Chengalpattu=Chingleput;Vellore,Ranipet,Tirupathur,Tiruvannamalai=North Arcot;Cuddalore,Viluppuram,Kallakurichi=South Arcot;Dharmapuri,Krishnagiri=Dharmapuri;Salem,Namakkal=Salem;Coimbatore,Erode,Tiruppur=Coimbatore;Madurai,Theni,Dindigul=Madurai;Tiruchirappalli,Karur,Perambalur,Ariyalur=Tiruchirappalli;Thanjavur,Thiruvarur,Nagapattinam,Mayiladuthurai=Thanjavur;Ramanathapuram,Sivaganga,Virudhunagar=Ramanathapuram;Tirunelveli,Tenkasi,Thoothukkudi=Tirunelveli'),
tr=T('North Tripura,Unakoti=North;Dhalai=North+South+West;South Tripura,Gomati=South;West Tripura,Khowai,Sepahijala=West'),
up=T('Muzaffarnagar,Shamli=Muzaffarnagar;Meerut,Baghpat,Ghaziabad,Hapur=Meerut;Gautam Buddha Nagar=Bulandshahr+Meerut;Moradabad,Amroha=Moradabad;Sambhal=Moradabad+Budaun;Etah,Kasganj=Etah;Aligarh=Aligarh;Hathras=Aligarh+Mathura;Agra=Agra;Firozabad=Agra+Mainpuri;Farrukhabad,Kannauj=Farrukhabad;Etawah,Auraiya=Etawah;Kanpur Dehat,Kanpur Nagar=Kanpur;Hamirpur,Mahoba=Hamirpur;Banda,Chitrakoot=Banda;Prayagraj,Kaushambi=Allahabad;Varanasi,Chandauli,Bhadohi=Varanasi;Mirzapur,Sonbhadra=Mirzapur;Azamgarh=Azamgarh;Mau=Azamgarh+Ballia;Gorakhpur,Maharajganj=Gorakhpur;Deoria,Kushinagar=Deoria;Basti,Siddharthnagar,Sant Kabir Nagar=Basti;Ambedkar Nagar=Faizabad;Ayodhya=Faizabad+Barabanki;Amethi=Sultanpur+Rae Bareli;Gonda,Balrampur=Gonda;Bahraich=Bahraich;Shravasti=Bahraich+Gonda'),
wb=T('Jalpaiguri,Alipurduar=Jalpaiguri;Darjeeling,Kalimpong=Darjeeling;Uttar Dinajpur,Dakshin Dinajpur=West Dinajpur;Purba Bardhaman,Paschim Bardhaman=Burdwan;North 24 Parganas,South 24 Parganas,Kolkata=24 Parganas;Purba Medinipur,Paschim Medinipur,Jhargram=Midnapore'))
RG=dict(ap=[(1,10,'S'),(11,19,'S+V'),(20,34,'V'),(35,52,'EG'),(53,53,'EG+Khammam'),(54,66,'WG'),(67,67,'WG+Khammam'),(68,68,'WG'),(69,84,'Krishna'),(85,101,'Guntur'),(102,113,'Prakasam'),(114,123,'Nellore'),(124,133,'Cuddapah'),(134,147,'Kurnool'),(148,161,'Anantapur'),(162,175,'Chittoor')],
 ts=[(1,10,'Adilabad'),(11,19,'Nizamabad'),(20,32,'Karimnagar'),(33,42,'Medak'),(43,71,'Hyderabad'),(72,85,'Mahbubnagar'),(86,97,'Nalgonda'),(98,109,'Warangal'),(110,119,'Khammam')])
# seats of today put together from the ground of two districts of that time
MIX={'gj-16':'Banaskantha+Mehsana','hr-10':'Ambala+Kurukshetra','hr-16':'Kurukshetra+Jind','hr-18':'Kurukshetra+Karnal','hr-35':'Jind+Karnal','hr-73':'Mahendragarh+Rohtak','gj-45':'Ahmedabad+Gandhinagar','gj-40':'Ahmedabad','mh-233':'Beed+Osmanabad'}
SEAT={g['properties']['i']:g['properties'] for g in json.load(open(B+'re13/data/seats.json'))['objects']['ac']['geometries']}
def allowed(st,i):
    if i in MIX:return tuple(MIX[i].split('+'))
    if st in RG:
        n=int(i.split('-')[1]);return next(tuple(g.split('+')) for a,b,g in RG[st] if a<=n<=b)
    if i not in SEAT:return ('Ladakh',)
    d=SEAT[i]['d'];return DP[st+'_' if st=='as' else st].get(d,(d,))
def one(st):
    t0=time.time();b=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));f=B+f'out12/old/bal/{st}_d.npz'
    if os.environ.get('AGAIN') and os.path.exists(f):b['O']=np.load(f)['O']
    else:np.savez_compressed(f,O=b['O'])
    O=b['O'].astype(np.int32);M=b['M'].astype(np.int32);ids=b['ids'];og=b['og'];n=len(og);m=len(ids);P=np.load(B+f'out12/old/{st}_p.npy').astype(np.float64)+1e-6;M=np.where((M>=0)&(M<m),M,-1)
    if M.min()<0:  # ground without a seat of today takes the nearest one
        q=(M<0)&(O>=0);i=nd.distance_transform_edt(M<0,return_distances=False,return_indices=True);M=np.where(q,M[i[0],i[1]],M)
    al=[allowed(st,i) for i in ids];G=sorted({g for a in al for g in a});gi={g:k for k,g in enumerate(G)};v=(O>=0)&(M>=0);Z=np.bincount(M[v]*n+O[v],P[v],minlength=m*n).reshape(m,n);Zc=np.bincount(M[v]*n+O[v],minlength=m*n).reshape(m,n)*1e-3
    S=np.zeros((n,len(G)))
    for x,a in enumerate(al):
        for g in a:S[:,gi[g]]+=(Z[x]+Zc[x])*(1 if len(a)==1 else .9)
    S/=np.maximum((Z+Zc).sum(0)[:,None],1e-9);L=np.log(np.maximum(S,.004))
    # numbers run district by district: the likeliest run of districts along them
    od=np.argsort([q[1] for q in og]);SW=1.2;C=L[od[0]].copy();bk=[]
    for k in od[1:]:
        j=int(C.argmax());stay=C>=C[j]-SW;bk.append(np.where(stay,np.arange(len(G)),j));C=np.where(stay,C,C[j]-SW)+L[k]
    g=int(C.argmax());own=np.zeros(n,int)
    for t in range(n-1,-1,-1):
        own[od[t]]=g
        if t:g=int(bk[t-1][g])
    A=np.zeros((m,n),bool)
    for x,a in enumerate(al):A[x]=np.isin(own,[gi[g] for g in a])
    bad=np.zeros_like(v);bad[v]=~A[M[v],O[v]];mv=float(P[bad].sum()/P[v].sum());big=[]
    for k in range(n):
        s=float((Z[:,k]*~A[:,k]).sum()/max(Z[:,k].sum(),1e-9))
        if s>.3:big.append((og[k][2],G[own[k]],round(s,2)))
    flow=collections.Counter()
    for x in range(m):
        for k in np.nonzero(~A[x]&(Z[x]>3000))[0]:flow[G[own[k]],SEAT[ids[x]]['d']]+=Z[x,k]/1000
    N=O.copy();setof=collections.defaultdict(list)
    for x,a in enumerate(al):setof[a].append(x)
    lost=[]
    for a,xs in setof.items():
        q=bad&np.isin(M,xs)
        if not q.any():continue
        # the cells of the same set of today's seats that already carry one of the district's old seats
        ok=np.isin(M,xs)&v&~bad
        if not ok.any():lost.append(a);continue
        ys,xs_=np.nonzero(q|ok);s=(slice(ys.min(),ys.max()+1),slice(xs_.min(),xs_.max()+1));i=nd.distance_transform_edt(~ok[s],return_distances=False,return_indices=True);sub=N[s];sub[q[s]]=O[s][i[0],i[1]][q[s]]
    e=voters(CODE[st]);z=pickle.load(open(B+f"out12/old/{'ts' if st=='ap' else 'ap'}_z.pkl",'rb'))[0].sum(0) if st in('ap','ts') else np.zeros(n)
    def fit(O):
        w=np.bincount(O[v],P[v],minlength=n)+z;E=np.array([e.get(q[1],np.nan) for q in og],float);ok=(w>500)&(E>0);r=w/E;r/=np.median(r[ok]);x=np.abs(np.log(r[ok]));return round(float(np.median(x)),3),round(float((x<np.log(1.3)).mean()),3),r
    # ground that changed its district since: a seat with a good part of its people outside keeps it unless the voters fit better without
    E=np.array([e.get(q[1],np.nan) for q in og],float);w0=np.bincount(O[v],P[v],minlength=n)+z;ok=(w0>500)&(E>0);md=np.median(w0[ok]/E[ok]);sz=np.array([float((Z[:,k]*~A[:,k]).sum()/max(Z[:,k].sum(),1e-9)) for k in range(n)]);bg=[k for k in np.argsort(-sz) if sz[k]>.08];N[bad&np.isin(O,bg)]=O[bad&np.isin(O,bg)];FULL=np.zeros_like(O)
    kept,gone=[],[]
    # their target again
    T_=O.copy()
    for a,xs in setof.items():
        q=bad&np.isin(M,xs)&np.isin(O,bg)
        if not q.any() or a in lost:continue
        ok2=np.isin(M,xs)&v&~bad;ys,xs_=np.nonzero(q|ok2);s=(slice(ys.min(),ys.max()+1),slice(xs_.min(),xs_.max()+1));i=nd.distance_transform_edt(~ok2[s],return_distances=False,return_indices=True);sub=T_[s];sub[q[s]]=O[s][i[0],i[1]][q[s]]
    w=np.bincount(N[v],P[v],minlength=n)+z;off=lambda w,k:np.where(ok[k],np.abs(np.log(np.maximum(w[k],1)/np.where(ok[k],E[k],1)/md)),0).sum()
    for k in bg:
        q=bad&(O==k)&(T_!=O);d=np.bincount(T_[q],P[q],minlength=n);ks=np.append(np.nonzero(d)[0],k);w2=w+d;w2[k]-=d.sum();x=off(w2,ks)-off(w,ks)
        if x<.12:N[q]=T_[q];w=w2;gone.append((og[k][2],G[own[k]],round(sz[k],2),round(float(x),2)))
        else:kept.append((og[k][2],G[own[k]],round(sz[k],2),round(float(x),2)))
    f0,f1=fit(O),fit(N);b['O']=N.astype(np.int16);pickle.dump(b,open(B+f'out12/old/{st}_o.pkl','wb'));r0,r1=f0[2],f1[2];w=[(og[k][2],round(float(r0[k]),2),round(float(r1[k]),2)) for k in np.argsort(-np.abs(np.log(np.maximum(r1,.01)/np.maximum(r0,.01))))[:6]]
    return st,f'districts {len(G)} moved {100*mv:.2f} % of the people; voters off by (median) {f0[0]} -> {f1[0]}, within a third {f0[1]} -> {f1[1]}; kept their ground in another district: {kept[:12]} given back: {gone[:12]} changed most: {w[:4]} {lost if lost else ""} {time.time()-t0:.0f} s'
if __name__=='__main__':
    ST=[s for s in(sys.argv[1:] or CODE) if s in RG or (s+'_' if s=='as' else s) in DP]
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,ST,chunksize=1):print(*x,flush=True)
