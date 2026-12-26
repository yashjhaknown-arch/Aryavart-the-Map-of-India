# district of every seat: today's (most of its people), and the one of 2011 where that was another -> out12/dnow.pkl
import json,pickle,collections,pandas as pd,sys,shapely,difflib,re
B='./';sys.argv=['x',B,B+'re13'];sys.path.insert(0,B)
from w10a import polys
t=json.load(open('./site/data/seats.json'));A=t['objects']['ac']['geometries'];P={g['properties']['i']:g['properties'] for g in A};G=dict(zip(P,polys(t,A)))
O=json.load(open(B+'bak12/data/seats.json'));O={g['properties']['i']:g['properties'] for g in O['objects']['ac']['geometries']}
l=json.load(open('./site/data/local.json'));o=l['objects'][list(l['objects'])[0]]['geometries'];DG=polys(l,o);nm={g['properties']['i'][2:]:g['properties']['n'] for g in o};dk=list(nm);T=shapely.STRtree(DG)
K=pickle.load(open(B+'out/key13.pkl','rb'));W=collections.defaultdict(set)
for s,(tv,_) in K.items():
    for q in tv:
        if q and q!='000000':W[q].add(s)
c=pickle.load(open(B+'out12/pt_n.pkl','rb'));C=pd.read_pickle(B+'out/cen.pkl');C=C[~C.index.duplicated()] if C.index.name=='tv' or 'tv' not in C else C.drop_duplicates('tv').set_index('tv');kp=C.kp.fillna(0).to_dict();S=collections.defaultdict(collections.Counter);mix=collections.Counter()
for q,L in c.items():
    if q not in W:continue
    z=sum(w for _,w in L) or 1
    for i,w in L:
        v=kp.get(q,0)*w/z
        if len(W[q])==1:S[i][next(iter(W[q]))]+=v
        else:mix[i]+=v
swap={'jk-7':'jk-9','jk-9':'jk-7'}
FIX={'ap-15':'Vizianagaram','ar-25':'Lower Subansiri','as-29':'Kamrup','as-37':'Kamrup Metropolitan','br-55':'Kishanganj','br-78':'Darbhanga','br-171':'Nalanda','cg-79':'Uttar Bastar Kanker','dl-68':'North East','gj-92':'Junagadh','jh-2':'Sahibganj','jh-3':'Sahibganj','jh-14':'Deoghar','jh-21':'Hazaribagh','jh-57':'Saraikela-kharsawan','jh-59':'Khunti','jh-76':'Palamu','jk-14':'Bandipore','jk-18':'Ganderbal','jk-21':'Srinagar','jk-23':'Srinagar','jk-26':'Srinagar','jk-28':'Badgam','jk-35':'Pulwama','jk-40':'Kulgam','ka-201':'Dakshina Kannada','kl-87':'Ernakulam','mn-32':'Thoubal','mn-40':'Imphal East','mp-21':'Datia','mz-38':'Lawangtlai','nl-55':'Mon','od-113':'Khordha','tn-6':'Thiruvallur','tn-12':'Chennai','tn-22':'Chennai','tn-26':'Chennai','tn-73':'Viluppuram','ts-69':'Hyderabad','uk-25':'Hardwar','up-55':'Ghaziabad','up-287':'Bahraich','wb-116':'North 24 Parganas','wb-127':'South 24 Parganas','py-29':'Mahe'}
f=lambda s:re.sub(r'[^a-z]','',re.sub(r'\bdistrict\b','',str(s).lower()));out={};kind=collections.Counter();low=[]
AR={}
for i,g in G.items():
    if g is not None:AR[i]=collections.Counter({dk[x]:G[i].intersection(DG[x]).area/G[i].area for x in T.query(G[i]) if dk[x][:2]==i[:2]})
odd=[]
for i,p in P.items():
    j=swap.get(i,i);s=S[j];n=sum(s.values());d11=FIX.get(i,p.get('d'))
    ok=0
    if n and n>mix[j]*1.5:
        k,v=s.most_common(1)[0];sh=v/n;ok=AR.get(i,{}).get(k,0)>=.35 or sh>.9 and i in FIX or AR.get(i,{}).get(k,0)>=.2 and v/n>.6 and len(s)>8
        if ok:kind['people']+=1
        elif AR.get(i):odd.append((i,p['n'],nm[k],round(sh,2),'by area',[(nm[a],round(b,2)) for a,b in AR[i].most_common(2)],d11))
    if not ok:
        a=sorted(((G[i].intersection(DG[x]).area/G[i].area,dk[x]) for x in T.query(G[i]) if dk[x][:2]==i[:2]),reverse=True)
        if not a:out[i]=(d11,None);kind['none']+=1;continue
        sh,k=a[0];kind['area']+=1
    now=nm[k]
    if sh<.5:low.append((i,p['n'],now,round(sh,2),d11))
    a,b=f(now),f(d11);same=a==b or difflib.SequenceMatcher(None,a,b).ratio()>.8 and abs(len(a)-len(b))<=3 or i[:2] in('dl',)
    out[i]=(now,None if same or not d11 else d11)
HAND={'ga-24':('South Goa',None),'jk-23':('Srinagar',None),'jk-26':('Srinagar',None),'mn-4':('Imphal East',None),'mn-7':('Imphal East',None),'mn-24':('Bishnupur',None),'sk-29':('Mangan (North)',None),'rj-157':('Pratapgarh',None),'ts-24':('Peddapalli','Karimnagar')}
for i in HAND:out[i]=HAND[i]
for i,(a,b) in list(out.items()):
    if i[:2]=='mh' and b=='Mumbai Suburban' or i[:3]=='wb-' and a=='Kolkata' and b in('South 24 Parganas','North 24 Parganas'):out[i]=(b,None)
if 0:[print('odd',*x) for x in odd];print(kind,'other name in 2011',sum(1 for v in out.values() if v[1]));print('below half',len(low),low[:20]);x=collections.Counter((i[:2],a,b) for i,(a,b) in out.items() if b);print(len(x))
x=collections.Counter((i[:2],a,b) for i,(a,b) in out.items() if b)
pickle.dump(out,open(B+'out12/dnow.pkl','wb'))

z=collections.defaultdict(list)
for (st,a,b),n in sorted(x.items()):z[st].append(f'{a}<{b}:{n}')
for k,v in z.items():print(k,' | '.join(v))
