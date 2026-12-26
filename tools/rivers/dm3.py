# large dams by state as the government counted them in 2023 -> rv/off23.pkl
import re,html,runpy,collections,pickle,numpy as np,shapely
s=open('rv/nr/pib1989133.html',encoding='utf8',errors='ignore').read();t=html.unescape(re.sub('<[^>]+>','\n',s));t=re.sub(r'\s*\n\s*','\n',t);i=t.find('State-wise List of Large Dams');L=[x.strip() for x in t[i:i+3000].split('\n') if x.strip()][6:]
P={};k=0
while k<len(L)-4:
    if re.fullmatch(r'\d+',L[k]) and re.search('[A-Za-z]',L[k+1]) and all(re.fullmatch(r'\d+',v) for v in L[k+2:k+5]):P[L[k+1]]=tuple(map(int,L[k+2:k+5]));k+=5
    else:k+=1
print(len(P),sum(v[0] for v in P.values()),sum(v[1] for v in P.values()))
DM=runpy.run_path('../tools/rivers/dams.py');D=DM['load']();C=collections.Counter(o['s'] for o in D);B=collections.Counter(o['s'] for o in D if o['st']==1)
print(D[0]);print(C.most_common(40))
AB={'Andhra Pradesh':'AP','Arunachal Pradesh':'AR','Assam':'AS','Bihar':'BR','Chhattisgarh':'CG','Goa':'GA','Gujarat':'GJ','Haryana':'HR','Himachal Pradesh':'HP','Jharkhand':'JH','Karnataka':'KA','Kerala':'KL','Madhya Pradesh':'MP','Maharashtra':'MH','Manipur':'MN','Meghalaya':'ML','Mizoram':'MZ','Nagaland':'NL','Odisha':'OD','Punjab':'PB','Rajasthan':'RJ','Sikkim':'SK','Tamil Nadu':'TN','Telangana':'TS','Tripura':'TR','Uttar Pradesh':'UP','Uttarakhand':'UK','West Bengal':'WB'}
for k,v in P.items():
    a=AB.get(k,k);print(k,v,'ours',C.get(a) or C.get(a.lower()),'built',B.get(a) or B.get(a.lower()))
pickle.dump(P,open('rv/off23.pkl','wb'))
O=[o for o in pickle.load(open('rv/od.pkl','rb')) if o['c']=='dam'];q=shapely.STRtree(shapely.points([(o['x']*.93,o['y']) for o in D]));n=collections.Counter();far=[]
for o in O:
    j=q.nearest(shapely.Point(o['x']*.93,o['y']));d=float(np.hypot((D[j]['x']-o['x'])*.93,D[j]['y']-o['y'])*111.32);o['near']=d
    if d>2:far.append(o)
print('open-map dams',len(O),'farther than 2 km from one of ours',len(far),'of these >=0.5 km long',sum(o['km']>=.5 for o in far),'>=1',sum(o['km']>=1 for o in far),'named',sum(bool(o['n']) for o in far))
print(collections.Counter(o['d'].split('-')[1] for o in far if o['km']>=.5).most_common(30))
for o in sorted([o for o in far if o['n']],key=lambda o:-o['km'])[:70]:print(o['n'][:44],round(o['km'],2),o['d'],round(o['near'],1),{k:v for k,v in o['t'].items() if k in('height','start_date','year_of_construction','construction','operator','wikipedia')})
