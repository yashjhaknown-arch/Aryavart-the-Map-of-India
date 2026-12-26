# the government's register of large dams (December 2025) read and tidied -> rv/nd.pkl
import json,re,collections as C,math,sys,pickle,difflib
B='./';sys.path.insert(0,B+'rv')
import pyarrow.parquet as pq,numpy as np,shapely,dams as DM
from geo import layer
PP,G=layer('./site/data/local.json','d');ID=[p['i'] for p in PP];DN=[p['n'] for p in PP];TR=shapely.STRtree(G)
def dms(s):
    m=[x for x in re.findall(r'[\d.]+',s or '') if x!='.'];v=[float(x) for x in m];return v[0]+(v[1]/60 if len(v)>1 else 0)+(v[2]/3600 if len(v)>2 else 0) if v else None
P=[f['properties'] for f in json.load(open(B+'dl20/dam.geojson',encoding='utf8'))['features']]
SC={'Maharashtra':'mh','Madhya Pradesh':'mp','Gujarat':'gj','Chhattisgarh':'cg','Rajasthan':'rj','Karnataka':'ka','Odisha':'od','Telangana':'ts','Andhra Pradesh':'ap','Uttar Pradesh':'up','Tamil Nadu':'tn','Jharkhand':'jh','Kerala':'kl','Uttarakhand':'uk','West Bengal':'wb','Bihar':'br','Himachal Pradesh':'hp','Punjab':'pb','Jammu and Kashmir':'jk','Meghalaya':'ml','Sikkim':'sk','Goa':'ga','Arunanchal Pradesh':'ar','Manipur':'mn','Andaman and Nicobar Island':'an','Assam':'as','Haryana':'hr','Mizoram':'mz','Ladakh':'la','Nagaland':'nl','Tripura':'tr'}
for p in P:p['x'],p['y']=dms(p['longitude']),dms(p['latitude']);p['s']=SC[p['state']]
def where(X):
    pts=shapely.points(X);a,b=TR.query(pts,predicate='intersects');r=np.full(len(X),-1);r[a]=b;return r
i=where(np.array([[p['x'],p['y']] for p in P]))
# distance to the state it names, km
S={s:shapely.union_all([g for g,d in zip(G,ID) if d.split('-')[1]==s]) for s in set(SC.values())}
kx=np.cos(np.radians(23));bad=[]
for p,k in zip(P,i):
    p['i']=ID[k] if k>=0 else None
    p['off']=0 if p['i'] and p['i'].split('-')[1]==p['s'] else round(S[p['s']].distance(shapely.Point(p['x'],p['y']))*108,1)
o=np.array([p['off'] for p in P]);print('outside the named state',(o>0).sum(),'over 3 km',(o>3).sum(),'over 10',(o>10).sum(),'over 50',(o>50).sum());print(C.Counter(p['s'] for p in P if p['off']>3).most_common(10));print([(p['dm_name'],p['s'],p['i'],p['off'],p['latitude'],p['longitude']) for p in P if p['off']>3][:14])
# district named by the register against where the point lies
nn=lambda s:re.sub(r'[^a-z]','',(s or '').lower());DS=C.defaultdict(list)
for k,d in enumerate(ID):DS[d.split('-')[1]].append((nn(DN[k]),k))
def fd(s,n):
    m=[(difflib.SequenceMatcher(None,nn(n),a).ratio(),k) for a,k in DS[s]];return max(m) if m else(0,-1)
C1=C.Counter();U=C.Counter();far=[]
cache={}
for p in P:
    if not p['district']:C1['none']+=1;continue
    key=(p['s'],p['district']);r,k=cache.setdefault(key,fd(*key))
    if r<.72:U[key]+=1;C1['unknown']+=1;continue
    d=G[k].distance(shapely.Point(p['x'],p['y']))*108;p['dk']=ID[k];p['doff']=round(d,1);C1['in' if d<=0 else 'near' if d<5 else 'to30' if d<30 else 'far']+=1
    if d>=30:far.append((p['dm_name'],p['s'],p['district'],DN[k],p['i'],round(d)))
print(C1);print('names not found',U.most_common(40));print(len(far),far[:25]);pickle.dump(P,open(B+'rv/nd.pkl','wb'))
