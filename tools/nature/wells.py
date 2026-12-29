# water in wells: depth below the ground in 24,000 observation wells of the Central Ground Water Board, 2013 to 2020
# makes data/wells.bin (place and the four seasons), data/wells.json (medians of states and districts), data/w/<state>.json (names and all readings)
import csv,collections,json,math,os,re,sys,statistics as st,numpy as np
B='work/';R='./';sys.path.insert(0,R+'tools/development')
from topo import feats
from shapely.geometry import Point
from shapely.strtree import STRtree
Z=[(a['i'],a['n'],a.get('s') or a['i'][2:4],g) for a,g in feats(R+'data/local.json')];T=STRtree([z[3] for z in Z])
rad=math.pi/180;sc=1000/((97.6-68)*rad);my=lambda y:math.log(math.tan(math.pi/4+y*rad/2));y0=my(37.3);proj=lambda x,y:((x-68)*rad*sc,(y0-my(y))*sc)
def slot(d):
    y,m=int(d[:4]),int(d[5:7])
    if m==12:return y+1,0
    if m<3:return y,0
    if m<6:return y,1
    if m in(7,8,9):return y,2
    if m in(10,11):return y,3
W=collections.defaultdict(lambda:collections.defaultdict(list));N={};C=collections.Counter()
for r in csv.DictReader(open(B+'gw/cgwb.csv',encoding='utf-8',errors='replace')):
    try:v=float(r['currentlevel']);la=float(r['latitude']);lo=float(r['longitude'])
    except ValueError:C['no number']+=1;continue
    s=slot(r['date'])
    if not s or not 2013<=s[0]<=2020:C['June, or outside 2013 to 2020']+=1;continue
    k=(r['station_name'].strip(),round(la,4),round(lo,4));W[k][s].append((r['date'],v));N[k]=r['state_name']
best={0:'01',1:'05',2:'08',3:'11'};O=[];med=lambda l:st.median(l) if l else None
SC={'Andaman And Nicobar Islands':'an','Andhra Pradesh':'ap','Arunachal Pradesh':'ar','Assam':'as','Bihar':'br','Chandigarh':'ch','Chhattisgarh':'cg','Delhi':'dl','Goa':'ga','Gujarat':'gj','Haryana':'hr','Himachal Pradesh':'hp','Jammu And Kashmir':'jk','Jharkhand':'jh','Karnataka':'ka','Kerala':'kl','Madhya Pradesh':'mp','Maharashtra':'mh','Meghalaya':'ml','Nagaland':'nl','Odisha':'od','Puducherry':'py','Punjab':'pb','Rajasthan':'rj','Tamil Nadu':'tn','Telangana':'ts','The Dadra And Nagar Haveli And Daman And Diu':'dn','Tripura':'tr','Uttar Pradesh':'up','Uttarakhand':'uk','West Bengal':'wb','Ladakh':'la'}
for k,h in W.items():
    o={}
    for s,l in h.items():
        b=[v for d,v in l if d[5:7]==best[s[1]]] or [v for d,v in l];o[s]=st.median(b)
    m=st.median(o.values());bad=[s for s,v in o.items() if v>4*m+15 or v<0]# a slipped decimal point
    C['readings left out']+=len(bad)
    for s in bad:del o[s]
    q=[[o[(y,i)] for y in range(2013,2021) if (y,i) in o] for i in range(4)]
    if len(q[1])<3 or len(q[3])<3:C['wells with too few years']+=1;continue
    P=Point(k[2],k[1]);j=[i for i in T.query(P) if Z[i][3].contains(P)]
    if not j:
        i=int(T.nearest(P));j=[i] if Z[i][3].distance(P)<.03 else []
    if not j:C['wells outside India']+=1;continue
    z=Z[j[0]];c=SC.get(N[k]);same=z[2]==c or {z[2],c}=={'jk','la'} 
    if not same:
        near=any(Z[i][2]==c for i in T.query(P.buffer(.1)) if Z[i][3].distance(P)<.1)
        if not near:C['wells not in the state they are listed under']+=1;continue
    a=[o[(y,3)] for y in(2013,2014,2015) if (y,3) in o];b=[o[(y,3)] for y in(2018,2019,2020) if (y,3) in o]
    O.append(dict(n=k[0],s=z[2],d=z[0],p=proj(k[2],k[1]),q=[med(x) for x in q],o=o,c=st.mean(b)-st.mean(a) if len(a)>1 and len(b)>1 else None))
print(dict(C));O.sort(key=lambda w:(w['s'],w['d'],w['n']));n=len(O);print('wells',n)
cm=lambda v:65535 if v is None else min(65000,round(v*100))
a=np.zeros((n,7),'<u2')
for i,w in enumerate(O):a[i]=[round(w['p'][0]*60),round(w['p'][1]*60),*[cm(v) for v in w['q']],65535 if w['c'] is None else 30000+max(-29000,min(29000,round(w['c']*100)))]
open(R+'data/wells.bin','wb').write(a.T.tobytes())
r1=lambda v:None if v is None else round(v,1)
def sm(L):
    ch=[w['c'] for w in L if w['c'] is not None]
    return[len(L)]+[r1(med([w['q'][i] for w in L if w['q'][i] is not None])) for i in range(4)]+[len(ch),sum(c>2 for c in ch),sum(c<-2 for c in ch)]
G=collections.defaultdict(list);H=collections.defaultdict(list)
for i,w in enumerate(O):w['i']=i;G[w['s']].append(w);H[w['d']].append(w)
J=dict(n=n,a=sm(O),s={s:[L[0]['i']]+sm(L) for s,L in G.items()},d={d:[L[0]['i']]+sm(L)[:5] for d,L in H.items()});json.dump(J,open(R+'data/wells.json','w'),separators=(',',':'))
os.makedirs(R+'data/w',exist_ok=True)
def nm(s):# the name of the place without the codes of the office
    o=re.sub(r'\s+',' ',s.replace('_',' ')).strip();t=re.sub(r'\((?:r\d|d|s|m|a|new|gwd|swid|gwd pz|pz|alt|vs|rs|u)\)?','',o,flags=re.I);t=re.sub(r'(?:(?<=[a-z\W\d])|\b)(?:20[01]\d\s*)?(?:P[zZ]|pz|D[wW]|dw|GWD|gwd|SWID|swid)\s*-?\s*(?:20[01]\d|\d{0,2})(?=$|[\s\-_(])',' ',t);t=re.sub(r'([a-z])(\d+)$',r'\1 \2',re.sub(r'\s+',' ',t).strip(' -,.(/'))
    if t.isupper() or t.islower():t=t.title()
    t=re.sub(r'[\s\-]+(i{1,3}|iv|v)$',lambda m:' '+m[1].upper(),t,flags=re.I) if re.search(r'[\s\-](i{1,3}|iv|v)$',t,re.I) else t
    return t if len(t)>1 else o
for s,L in G.items():json.dump(dict(n=[nm(w['n']) for w in L],v=[','.join('' if (y,i) not in w['o'] else f"{w['o'][(y,i)]:.1f}".rstrip('0').rstrip('.') for y in range(2013,2021) for i in range(4)) for w in L]),open(R+f'data/w/{s}.json','w'),separators=(',',':'),ensure_ascii=False)
print('all',J['a'],os.path.getsize(R+'data/wells.bin'),os.path.getsize(R+'data/wells.json'),sum(os.path.getsize(R+'data/w/'+f) for f in os.listdir(R+'data/w')))
print({s:v[1:] for s,v in sorted(J['s'].items(),key=lambda x:-x[1][3])})
