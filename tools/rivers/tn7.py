# the full tunnel list: known ones (official lengths and years) + every mapped tunnel with a hill above it
import pickle,json,re,collections,numpy as np,pandas as pd,shapely
from scipy.spatial import cKDTree
U=pickle.load(open('rv/tu.pkl','rb'));R=json.load(open('./site/data/rivers.json'));K=R['t'];used,free=pickle.load(open('rv/tm.pkl','rb'))
byi={i:j for j,i in used.items()}
def find(lo,la,s,km,tol=.35,r=.05):
    B=[(abs(x['km']-km),j) for j,x in enumerate(U) if x['s']==s and float(np.hypot(x['p'][:,0]-lo,x['p'][:,1]-la).min())<r and abs(x['km']/km-1)<tol];return min(B)[1] if B else None
NM={K[i][0]:i for i in range(len(K))}
def force(n,lo,la,s,km,tol=.45):
    i=NM[n];j=find(lo,la,s,km,tol);print('forced',n,K[i][5],'->',j is not None and round(U[j]['km'],2));byi[i]=j if j is not None else byi.get(i)
force('Kuthiran Tunnel',76.382,10.572,'road',.57);force('Sivok–Rangpo tunnel T-10',88.49,27.11,'rail',5.24);force('T-23, Udhampur–Chak Rakhwal',75.131,32.942,'rail',2.5)
# rows of the Wikipedia list whose length the map does not confirm
DROP={'Ankola tunnel (T-84)','Khowai tunnel','Mohape tunnel','Tamenglong tunnel (T-8)'}
# more rows of that list, confirmed by the map: name, km, year, lon, lat
MORE=[('Ramling tunnel',1.936,2007,76.0,18.25),('Bogada tunnel',1.6,1936,78.77,15.42),('T-24, Udhampur–Chak Rakhwal',1.535,2014,75.096,32.941),('T-26, Chak Rakhwal–Katra',1.352,2014,75.01,32.95),('Zhobo tunnel',1.225,2020,85.43,23.6),('Bhanwar Tonk tunnel',1.024,1907,81.9,22.62)]
V=pd.read_pickle('rv/vp.pkl');KT=cKDTree(np.c_[V.x*.92,V.y]);VN=V.tv_name.tolist()
def near(p):
    m=p[len(p)//2];d,i=KT.query([m[0]*.92,m[1]],k=1);return re.sub(r'\s+',' ',re.sub(r'\(.*?\)|\b(No|Alias)\b.*','',VN[i])).strip().title(),d*111.32
Q='!#$%&()*+,-./0123456789:;=?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]^_`abcdefghijklmnopqrstuvwxyz{|}~'
def prof(x,n=26):
    h=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(x['h'])),x['h']);a,b=float(h.min()),float(h.max());return [int(round(a)),int(round(b)),''.join(Q[int(round((v-a)/max(1,b-a)*80))] for v in h)]
def label(x):
    N=x['n'];T=None
    for v in N:
        m=re.match(r'^T ?-?(\d+\w?) ?: ?(.+)',v)
        if m:return f"{re.sub(r' Tunnel$',' tunnel',m[2].strip())} (T-{m[1]})"
    for v in N:
        m=re.match(r'^(.*New Line).*Tunn\w* No\.? ?0?(\d+\w?)',v) or re.match(r'^(.*?)[,/ ]+Tunnel No\.? ?0?(\d+\w?)',v)
        if m:return f"Tunnel {m[2]}, "+{'Rishikesh':'Rishikesh–Karnaprayag line'}.get(m[1][:9],m[1].strip())
    for v in N:
        if re.search('tunnel',v,re.I) and v.isascii() and not re.match(r'^Tunnel [\d+ ]+$',v) and not re.search('egress',v,re.I):return re.sub(r'\bTunnel\b','tunnel',v[0].upper()+v[1:])
    for v in N:
        m=re.match(r'^Tunnel (\d+)( ?\+ ?(\d+))?$',v)
        if m:return ('Tunnels %s and %s'%(m[1],m[3]) if m[3] else 'Tunnel '+m[1])+', '+LINE(x)
    return None
def LINE(x):
    a,b=x['p'][len(x['p'])//2]
    return 'Jammu–Udhampur line' if a>74.8 and b>32.6 and b<32.93 else 'Udhampur–Katra line' if a>74.8 and b>32.6 else 'Bhor Ghat, Mumbai–Pune line' if 73.3<a<73.42 and 18.7<b<18.84 else 'Panvel–Karjat line' if 73<a<73.35 and 18.85<b<19.05 else 'Thal Ghat' if 73.4<a<73.6 and 19.6<b<19.8 else x['d']
LN=[('Rishikesh','Rishikesh–Karnaprayag line'),('Katra - Banihal','Katra–Banihal line'),('Bhanupali','Bhanupli–Bilaspur line'),('Bolangir - Khurda','Khurda Road–Balangir line'),('Krishnapatnam','Obulavaripalle–Krishnapatnam line'),('Lumding - Silchar','Lumding–Silchar line'),('Agartala - Karimganj','Agartala–Karimganj line'),('Agartala - Sabroom','Agartala–Sabroom line'),('Bhairabi','Bairabi–Sairang line'),('Dimapur - Kohima','Dimapur–Kohima line'),('Bidar Gulbarga','Bidar–Kalaburagi line'),('Barkakana','Barkakana–Tatisilwai line'),('Mumbai-Pune Railway','Mumbai–Pune line'),('Konkan','Konkan Railway'),('Tetelia','Tetelia–Shillong line'),('Vasai Road','Vasai Road–Roha line'),('Udhampur Katra','Udhampur–Katra line'),('Western Dedicated','Western freight corridor'),('Indore - Dahod','Indore–Dahod line'),('Kalka','Kalka–Shimla railway'),('Nilgiri','Nilgiri Mountain Railway')]
RN=[('Mumbai - Pune Expressway','Mumbai–Pune Expressway'),('Samruddhi','Samruddhi Expressway'),('Samruddhi Mahamarg','Samruddhi Expressway'),('Delhi - Vadodara Expressway','Delhi–Mumbai Expressway'),('Delhi - Mumbai Expressway','Delhi–Mumbai Expressway'),('Pune Ring Road','Pune Ring Road'),('Rewa Sidhi','Rewa–Sidhi highway'),('Airoli','Airoli–Katai Naka road'),('Eastern Freeway','Eastern Freeway, Mumbai'),('Delhi-Dehradun','Delhi–Dehradun Expressway'),('Delhi–Dehradun','Delhi–Dehradun Expressway')]
def way(x):
    s=' | '.join(x['n']+x['r'])
    for a,b in(LN if x['s']=='rail' else RN):
        if a in s:return b
    if x['s']=='road':
        for r in x['r']:
            if re.fullmatch(r'\d+[A-Z]*',r):return 'NH '+r
            m=re.fullmatch(r'NH ?(\d+[A-Z]*)',r)
            if m:return 'NH '+m[1]
        for r in x['r']:
            m=re.fullmatch(r'SH ?(\d+)',r)
            if m:return 'SH '+m[1]
    return None
O=[];taken=set()
for i,t in enumerate(K):
    if t[0] in DROP:continue
    j=byi.get(i);x=U[j] if j is not None else None;o=dict(n=t[0],k=t[1],lo=t[2],la=t[3],d=None,km=t[5],st=t[6],y=t[7],b=t[8],t=t[9],q=t[10],src='known')
    if x is not None:taken.add(j);m=x['p'][len(x['p'])//2];o.update(lo=float(m[0]),la=float(m[1]),d=x['d'],tb=x['tubes'],cv=x['cov'],pf=prof(x),mk=x['km'])
    O.append(o)
for n,km,y,lo,la in MORE:
    j=find(lo,la,'rail',km,.2)
    if j is None or j in taken:print('no match for',n);continue
    x=U[j];taken.add(j);m=x['p'][len(x['p'])//2];O.append(dict(n=n,k=1,lo=float(m[0]),la=float(m[1]),d=x['d'],km=km,st=0,y=y,b=1,t='',q='rail',src='known',tb=x['tubes'],cv=x['cov'],pf=prof(x),mk=x['km']))
KN=[(o['lo'],o['la'],o['k'],o['st'],o['km']) for o in O if o['k']<2]
C=[]
for j,x in enumerate(U):
    if j in taken or x['km']<.3 or x['w']&{'is_abandoned','is_disused'} or re.search('underpass',' '.join(x['n']),re.I):continue
    named=any(re.search('tunnel',v,re.I) for v in x['n'])
    if x['cov']<15 and not(named and x['s']=='rail'):continue
    m=x['p'][len(x['p'])//2]
    if x['s']=='rail' and 'is_under_construction' in x['w'] and 93.62<m[0]<93.80 and 24.78<m[1]<24.9:continue
    C.append((j,x))
print('mapped, not on the old list',len(C))
seen=[]
for j,x in sorted(C,key=lambda t:-t[1]['km']):
    m=x['p'][len(x['p'])//2];l=label(x);w=way(x)
    dup=next((o for o in seen if o['s']==x['s'] and np.hypot(o['m'][0]-m[0],o['m'][1]-m[1])<.006 and x['km']>o['km']*.55 and (o['l']==l) and x['s']=='road'),None)
    if dup:dup['o']['tb']+=x['tubes'];continue
    p,pd_=near(x['p']);o=dict(n=l or ((w+' tunnel' if w and x['s']=='road' else 'Rail tunnel' if x['s']=='rail' else 'Road tunnel')),near=None if l else p,w=w,k=0 if x['s']=='road' else 1,lo=float(m[0]),la=float(m[1]),d=x['d'],km=round(x['km'],2),st=int('is_under_construction' in x['w']),y=0,b=-1,t='',q='osm',src='map',tb=x['tubes'],cv=x['cov'],pf=prof(x));O.append(o);seen.append(dict(s=x['s'],m=m,km=x['km'],l=l,o=o))
pickle.dump(O,open('rv/tall.pkl','wb'));print('all tunnels',len(O),collections.Counter((o['src'],o['k'],o['st']) for o in O))
print('km open road',round(sum(o['km'] for o in O if o['k']==0 and o['st']==0),1),'rail',round(sum(o['km'] for o in O if o['k']==1 and o['st']==0),1))
import random;random.seed(4)
for o in random.sample([o for o in O if o['src']=='map'],40):print(o['n'],'|',o['near'],'|',o['w'],'|',o['km'],o['st'],o['d'],o['tb'],round(o['cv']))
