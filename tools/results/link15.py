# every seat's earlier results again: 1974-2008 by official seat number on the lined-up old map, before that by name; then the corrections found by hand
import pickle,sys,json,re,collections,numpy as np,importlib.util,time
from multiprocessing import Pool
B='.';T0=time.time();sys.path.insert(0,B);sys.argv=['x',B]
sp=importlib.util.spec_from_file_location('b4','../tools/seats/b4.py');b4=importlib.util.module_from_spec(sp);sys.modules['b4']=b4;sp.loader.exec_module(b4);N=b4.N;sim=b4.sim
import ali
S,seats=pickle.load(open(B+'/out/s3.pkl','rb'));CON=pickle.load(open(B+'/out12/con12.pkl','rb'));_o,PO,_b=pickle.load(open(B+'/out12/x14/pre15.pkl','rb'));PRE=_o['ac'];BAD=_b['ac'];AL=pickle.load(open(B+'/out12/ali.pkl','rb'))
_q=pickle.load(open(B+'/out12/x14/pre14.pkl','rb'));   # Mahe
a7,a9=[next(x for x in seats if x['st']=='jk' and x['no']==n) for n in(7,9)]
for k in('g','full','cen','iou','dist','est'):
    if k in a7 or k in a9:a7[k],a9[k]=a9.get(k),a7.get(k)
code=__import__('over13').code
__import__('over13').newg(seats)
BY=collections.defaultdict(dict)
for c in CON:
    if not c['by']:BY[c['st'],c['y'],c['a']][c['no']]=c
BE=collections.defaultdict(list)
for c in CON:
    if c['by'] and (c['dl'] in(1,2,3) or c['dl']==4 and c['st'] in('Assam','Jammu_&_Kashmir')):BE[c['st']].append(c)
# the name an old seat carried in its last election
def oldname(c,no,fallback):
    for (st,y,a),v in sorted(AL.get(c,{}).items(),key=lambda e:-e[0][1]):
        j=v[0].get(no)
        if j in BY[st,y,a]:return BY[st,y,a][j]['name']
    return fallback
ON={(c,no):oldname(c,no,nm) for (k,c,no),(nm,x,y) in PO.items() if k=='ac'}
POS=collections.defaultdict(list)
for (k,c,no),(nm,x,y) in PO.items():
    if k=='ac':POS[c].append((no,ON[c,no] or nm,x,y))
km=lambda a,b:111*np.hypot((a[0]-b[0])*.92,a[1]-b[1])
SR={18,19,20,21,22,23,24,25}   # Srinagar: the old map has these shapes under the wrong names
why=collections.Counter()
from same12 import same,key
import os
EV=pickle.load(open(B+'/out12/cand15.pkl','rb')) if os.path.exists(B+'/out12/cand15.pkl') else {}
# known successions the old drawing cannot show (city seats)
HAND={'ap-94':'Guntur-II','ap-95':'Guntur-I','br-172':'Bihar','br-182':'Patna West','br-183':'Patna Central','br-184':'Patna East','gj-45':'Sarkhej','gj-51':'Dariapur- Kazipur','jk-22':'Sonawar','jk-23':'Amira Kadal','jk-26':'Batmaloo','ka-72':'Hubli','ka-73':'Hubli Rural','ka-74':'Dharwad','ka-71':'Dharwad Rural','ka-202':'Surathkal','ka-203':'Mangalore','ka-204':'Ullal','kl-28':'Calicut-II','kl-27':'Calicut-I','kl-133':'Trivandrum North','kl-134':'Trivandrum West','mh-166':'Andheri','mh-175':'Santacruz','mh-179':'Matunga','mh-180':'Naigaum','ml-18':'Jaiaw','ml-19':'Laban','ml-21':'Malki-Nongthymmai','mp-98':'Jabalpur Central','rj-100':'Ajmer West','rj-127':'Sardarpura','rj-128':'Jodhpur','rj-129':'Sursagar','tn-140':'Tiruchirapalli-II','tn-141':'Tiruchirapalli-I','tn-19':'Chepauk','ts-59':'Himayatnagar','ts-63':'Asafnagar','ts-65':'Maharajgunj','uk-21':'Dehradun','up-89':'Agra East','wb-116':'Belgachia East','wb-157':'Garden Reach','wb-228':'Kharagpur Rural','cg-49':'Raipur Rural','cg-51':'Raipur Town','mh-176':'Kherwadi','mh-165':'Amboli','mh-147':'Thane','mh-205':'Haveli','mh-275':'Sangrul','mh-274':'Karvir','mh-183':'Shivadi','mp-16':'Lashkar East','mp-17':'Lashkar West','mp-152':'Bhopal South','pb-34':'Jullundur South','rj-189':'Kota','rj-190':'Kota','ka-44':'Gulbarga','ka-45':'Gulbarga','ts-61':'Khairatabad','ts-105':'Hanamkonda','ts-106':'Warangal','ap-22':'Visakhapatnam-I','mp-21':'Bhander'}
HAND.update({'mh-142':'Ambernath','mh-106':'Aurangabad East','ts-44':'Medchal','mp-14':'Morar','tn-117':'Thondamuthur','wb-108':'Titagarh'})
NOT={'sk-32','mh-171','rj-50','rj-51','jk-75','mz-17','mp-153'}
HANDMISS=[]
H1=dict({'cg-21':'Katghora','dl-9':'Nanloi Jat','gj-105':'Bhavnagar South','mh-132':'Vasai','mh-134':'Bhiwandi','mz-22':'Khawzawl','pb-25':'Beas','pb-104':'Bhadaur','tn-7':'Villivakkam','ts-47':'Medchal','ts-49':'Malakpet','uk-60':'Ramnagar','up-10':'Kairana','up-21':'Bijnor','up-40':'Amroha','up-323':'Gorakhpur','cg-13':'Tapkara','pb-3':'Pathankot','rj-164':'Banswara','tn-3':'Tiruttani','wb-89':'Hanskhali','wb-90':'Ranaghat East','wb-149':'Sonarpur','up-51':'Chhaprauli','up-74':'Gangiri'});P14=pickle.load(open(B+'/out12/x14/pre15.pkl','rb'))[0]['ac']
def choose(x):
    st,no=x['st'],x['no'];c=code[st];i=f'{st}-{no}';g=x['g'].centroid;D={o:km((X,Y),(g.x,g.y)) for o,m,X,Y in POS[c]};M={o:m for o,m,X,Y in POS[c]}
    k=collections.Counter({o:n_ for n_,d,o,m in EV.get((st,no),[])});small=x['g'].area*111.2**2*np.cos(np.radians(g.y))<170
    if i in H1:
        L=max((sim(N(ON[c,p[2]] or p[3]),N(H1[i])),p) for p in P14[st,no])
        if L[0]>.85:return 1,L[1]
        q=max((sim(N(m),N(H1[i])),o) for o,m in M.items() if D[o]<60);print('hand link not under it any more',i,x['name'],H1[i],q);return 2,(.9,q[1],M[q[1]])
    if i in HAND:
        q=[(sim(N(m),N(HAND[i])),o) for o,m in M.items() if D[o]<90];q=max(q)
        if q[0]>.85:return 2,(.99,q[1],M[q[1]])
        HANDMISS.append((i,HAND[i],q,M[q[1]]))
    if i in NOT:return 0,None
    L=[p for p in PRE.get((st,no),[]) if not(st=='jk' and p[2] in SR)];flag=st=='jk' and no in range(19,27);nm=lambda p:ON[c,p[2]] or p[3];T=L[0] if L and not flag else None
    b=max((p for p in L if p[0]>=.15 and (p[0]>=.25 or p[0]>=.5*L[0][0]) and same(nm(p),x['name'])),key=lambda p:(same(nm(p),x['name'])>.95,k[p[2]]>1,p[0]),default=None)
    rob=T and T[0]>=.28 and T[5]>=.55*T[0]
    if b and not flag:
        if T is not b and T[0]>2.5*b[0] and k[T[2]]>=k[b[2]]+(2 if b[0]>=.25 else 1) and rob:return 1,T
        if T is not b and T[0]>=1.5*b[0] and k[T[2]]>=k[b[2]]+2 and rob:return 1,T       # more of the people and more of the politicians outweigh the same name
        return 1,b
    if rob and not flag:                       # nearly as much area, and the same people stood there: that seat it is
        Q=[p for p in L if p[0]>=.25 and (p[0]>=.5*T[0] and k[p[2]]>=k[T[2]]+2 or p[0]>=.8*T[0] and k[p[2]]>=k[T[2]]+1)]
        if Q:return 1,max(Q,key=lambda p:(k[p[2]],p[0]))
    E=sorted(((n_,-D[o],o) for o,n_ in k.items() if D[o]<=15),reverse=True);C=E[0] if E and E[0][0]>=2 and (len(E)<2 or E[1][0]<E[0][0]) else None
    q=max(((same(m,x['name']),k[o],-D[o],o,m) for o,m in M.items() if D[o]<25 and same(m,x['name'])),default=None)
    if q:
        if rob and k[T[2]]>=2 and not q[1]:return 1,T
        if C and not q[1] and C[0]>=2 and D[q[3]]>8:return 2,(.9,C[2],M[C[2]])
        return 2,(q[0],q[3],q[4])
    bs,ds=key(x['name'])
    if small or not rob:
        near=[o for o in M if D[o]<16 and key(M[o])[0]==bs]                      # the town's own old seats
        p=[o for o in near if not key(M[o])[1]];pk=[o for o in near if k[o]]
        w=[o for o in M if D[o]<16 and k[o] and {t for t in re.split('[^a-z]+',M[o].lower()) if len(t)>4}&{t for t in re.split('[^a-z]+',x['name'].lower()) if len(t)>4}-{'nagar','north','south','central','sadar','rural'}]
        if pk and not(rob and T[2] in pk) and not(rob and k[T[2]]>max(k[o] for o in pk)):o=max(pk,key=lambda o:k[o]);return 2,(.9,o,M[o])
        if p and ds and not(rob and T[2] in p) and not(rob and k[T[2]]):return 2,(.9,p[0],M[p[0]])
        if w and not(rob and k[T[2]]):o=max(w,key=lambda o:k[o]);return 2,(.88,o,M[o])
        if rob and small and C and not k[T[2]]:return 2,(.9,C[2],M[C[2]])
        if rob and small and near and T[2] in near and key(M[T[2]])[1]!=ds and T[5]<.75 and not k[T[2]] and key(M[T[2]])[1]:return 0,None
        if not rob and C:return 2,(.9,C[2],M[C[2]])
    return (1,T) if rob else (0,None)
from old3 import CODE
def choose2(x):
    k,b=choose(x);i=f"{x['st']}-{x['no']}";L=PRE.get((x['st'],x['no']),[])
    # on the corrected borders a link by name must have some ground under it
    if k==2 and x['st'] in CODE and i not in HAND and i not in H1 and not(x['st']=='jk' and x['no'] in range(19,27)) and L:
        c=code[x['st']];s=next((p[0] for p in L if p[2]==b[1]),0);kk=collections.Counter({o:n_ for n_,d,o,m in EV.get((x['st'],x['no']),[])});T=L[0];sm=same(b[2],x['name'])
        if s<.15 and not sm:OFF.append((i,x['name'],b[2],round(s*100),kk[b[1]],'->',ON.get((c,T[2])),round(100*T[0]),kk[T[2]]));return (1,T) if T[0]>=.28 else (0,None)
        if s<.2 and sm:
            t=T[0]>=.5 and T[0]>=3*s and kk[T[2]]>kk[b[1]] or s<.05 and T[0]>=.6 and kk[T[2]]>=kk[b[1]];OFF.append((i,x['name'],b[2],round(s*100),kk[b[1]],'->' if t else 'stays; most from',ON.get((c,T[2])),round(100*T[0]),kk[T[2]]))
            if t:return 1,T
    return k,b
OFF=[]
CH={(x['st'],x['no']):choose2(x) for x in seats};print('by name without ground, now by people:',OFF)
for x in seats:
    k,b=CH[x['st'],x['no']];x['pre']=[(b[0],b[1],b[2],ON[code[x['st']],b[2]] or b[3])] if k==1 else [];why[k]+=1
print('earlier seat by area, by name, none:',why[1],why[2],why[0],'hand list not found:',HANDMISS)
def era1(x):               # contests on the old borders, by number
    k,b=CH[x['st'],x['no']]
    if not k:return []
    c=code[x['st']];no=b[2] if k==1 else b[1];out=[];maps=AL[c]
    for (st,y,a),v in maps.items():
        if x['st']=='uk' and y<2002:continue
        if v[1]=='order' and (st in('Jammu_&_Kashmir','Arunachal_Pradesh','Mizoram','Delhi')):continue    # other borders again: by name below
        j=v[0].get(no)
        if j in BY[st,y,a]:out.append((BY[st,y,a][j],k))
    for st in{s for s,_,_ in maps}:
        for e in BE[st]:
            if not 1974<=e['y']<=(2023 if x['st'] in('as','jk') else 2008):continue
            m=[(y,a) for (s,y,a) in maps if s==st and y<=e['y'] and maps[s,y,a][1]!='order' or s==st and y<=e['y'] and s not in('Jammu_&_Kashmir','Arunachal_Pradesh','Mizoram','Delhi')]
            if not m:continue
            y,a=max(m);j=maps[st,y,a][0].get(no);w=BY[st,y,a].get(j)
            if w and e['no']==j and (sim(N(e['name']),N(w['name']))>.6 or c=='S23'):out.append((e,k))
            elif w and e['no']!=j and sim(N(e['name']),N(w['name']))>.92 and sum(1 for q in BY[st,y,a].values() if sim(N(q['name']),N(e['name']))>.92)==1:out.append((e,k))
    return out
def cov(st):                # old numbers cover this election, so nothing by name for it
    return {(s,y,a) for (s,y,a),v in AL[code[st]].items() if not(v[1]=='order' and s in('Jammu_&_Kashmir','Arunachal_Pradesh','Mizoram','Delhi')) and not(st=='uk' and y<2002)}
b4.seats=seats;b4.S=S;b4.CON=CON
P2=collections.defaultdict(list)
for (k,c,no),(nm,x,y) in PO.items():
    if k=='ac' and not(c=='S09' and no in SR):
        for q in{N(nm),N(ON[c,no] or nm)}:P2[q].append((x,y))
for x in seats:
    q=N(x['name'])
    if not P2[q]:P2[q].append((x['g'].centroid.x,x['g'].centroid.y))
b4.PRE={k:v for k,v in P2.items() if v and k};b4.GEN={}
for c in CON:
    if len(b4.PRE.get(N(c['name']),[]))==1:b4.GEN.setdefault(c['st'],{})[N(c['name'])]=b4.PRE[N(c['name'])][0]
STN=dict(BR='Bihar',UP='Uttar_Pradesh',AS='Assam',MP='Madhya_Pradesh',MD='Madras',BO='Bombay')
WS={'uk-19':'UP','uk-20':'UP','uk-32':'UP','uk-35':'UP','uk-60':'UP','uk-61':'UP','nl-45':'AS','wb-56':'BR','wb-217':'BR','wb-246':'BR','wb-82':'BR','wb-181':'BR','mh-261':'MP','ka-96':'MD','kl-118':'MD','rj-90':'BO','rj-161':'BO','uk-66':'UP','uk-38':'UP','rj-185':'BO'}
LA={'as-38':['Sarukhetri'],'as-114':['Lakhimpur'],'br-18':['Madhubani'],'br-73':['Madhepur'],'br-81':['Jainagar','Jai Nagar'],'br-182':['Baniapur'],'br-186':['Minapur'],'br-193':['Barharia'],'dl-57':['Paharganj'],'gj-112':['Sanand'],'gj-117':['Ahmedabad'],'hp-28':['Nahan'],'ka-216':['Krishnarajpet','Krishnarajnagar','Krishnarajapet'],'kl-26':['Alathur'],'kl-77':['Arur'],'mh-86':['Mukhed'],'mh-87':['Mukhed'],'mh-106':['Aurangabad West'],'mh-107':['Aurangabad West'],'mh-109':['Aurangabad West'],'mh-248':['Sholapur City South'],'mn-32':['Wangkhei'],'mp-25':['Shivpur'],'mp-206':['Indore I'],'mp-210':['Indore I'],'pb-15':['Amritsar South'],'rj-71':['Nagaur'],'tn-8':['Kadambattur'],'tn-191':['Madurai East'],'tn-194':['Madurai East'],'tr-6':['Old Agartala'],'tr-7':['Rajnagar'],'ts-100':['Chalakurthi'],'ts-113':['Alair'],'uk-53':['Bageshwar'],'up-72':['Atrauli'],'up-143':['Khairabad'],'up-242':['Hasanganj'],'up-279':['Jalalpur'],'wb-33':['Kaliganj'],'wb-34':['Kaliganj'],'wb-67':['Burdwan'],'wb-72':['Bharatpur'],'wb-88':['Krishnagar'],'wb-159':['Bhagabanpur'],'wb-166':['Shyampur'],'wb-178':['Uluberia North'],'wb-197':['Hanskhali'],'wb-204':['Panskura West']}
# single contests that belong to another seat of the same name (seen from their neighbours' numbers)
ONE={('hr-44','Punjab',1952,0,102),('br-203','Bihar',1972,1,271),('tn-76','Madras',1967,1,67),('mp-113','Madhya_Pradesh',1970,1,174),('pb-1','Punjab',1952,0,48),('gj-18','Bombay',1952,0,165),('ap-46','Andhra_Pradesh',1955,0,68),('ap-46','Andhra_Pradesh',1962,0,82),('br-71','Bihar',1957,0,108),('br-71','Bihar',1967,0,129),('br-71','Bihar',1969,0,129),('br-71','Bihar',1972,0,129)}
ADD=[('br',54,'Bihar',1957,108)]
def wrong(i,o,k):
    if (i,o['st'],o['y'],o['by'],o['no']) in ONE:return True
    if k==0:return False
    if i in WS and o['st']==STN[WS[i]]:return True
    if i=='jh-23' and o['st']=='Bihar' and o['by'] and o['y'] in(2009,2024):return True
    if i=='mh-71' and o['st']=='Madhya_Pradesh' and o['y']>=1957:return True
    return k==2 and (any(sim(N(o['name']),N(q))>.9 for q in LA.get(i,[])) or not(same(o['name'],NMX[i]) or PRN.get(i) and same(o['name'],PRN[i])))
NMX={f"{x['st']}-{x['no']}":x['name'] for x in seats};PRN={f'{a}-{b}':(ON[code[a],v[1][2]] or v[1][3]) if v[0]==1 else v[1][2] for (a,b),v in CH.items() if v[0]}
pickle.dump(CH,open(B+'/out12/x14/ch15.pkl','wb'));pickle.dump((ON,EV,PRE,{x['st']+'-'+str(x['no']):x['name'] for x in seats}),open(B+'/out12/x14/ch15x.pkl','wb'))
if __name__=='__main__' and not __import__('os').environ.get('ONLY'):
    with Pool(4) as p:R=dict(p.map(b4.link,sorted(S,key=lambda s:-sum(1 for x in seats if x['st']==s)),chunksize=1))
    out={}
    for st,L in R.items():
        X={x['no']:x for x in seats if x['st']==st};cv=cov(st);out[st]=[]
        for no,rows,pre in L:
            cur=[(o,0) for o,k,ov in rows if k==0];old=era1(X[no]);seen={(o['st'],o['y'],o['by'],o['a'] if not o['by'] else o['m']) for o,_ in cur+old};nm=[]
            for o,k,ov in rows:
                if k==2 and o['y']<1974 or k and (o['st'],o['y'],o['a']) not in cv and not o['by'] or k and o['by'] and (o['y']<1974 or not any(s==o['st'] and y<=o['y'] for s,y,a in cv)):
                    if (o['st'],o['y'],o['by'],o['a'] if not o['by'] else o['m']) not in seen:nm.append((o,2))
            for a in ADD:
                if a[:2]==(st,no) and not any(o['y']==a[3] and not o['by'] for o,_ in nm):nm.append((next(c for c in CON if c['st']==a[2] and c['y']==a[3] and c['no']==a[4] and not c['by']),2))
            out[st].append((no,sorted([q for q in cur+old+nm if not wrong(f'{st}-{no}',*q)],key=lambda o:(o[0]['y'],o[0]['by'],o[0]['m'],o[0]['a'])),CH[st,no]))
    pickle.dump(out,open(B+'/out12/x14/link15.pkl','wb'));print('rows',sum(len(r) for L in out.values() for _,r,_ in L),round(time.time()-T0))
