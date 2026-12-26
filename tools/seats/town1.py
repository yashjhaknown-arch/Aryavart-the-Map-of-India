# is the town that gave a seat its name inside the outline of that seat?
import pickle,pandas as pd,json,numpy as np,shapely,sys,re,collections,difflib,os
B='./';sys.argv=['x',B,B+'re12'];sys.path.insert(0,B)
from w10a import seats
PR,G=seats();G={p['i']:g for p,g in zip(PR,G)};N={p['i']:p['n'] for p in PR}
if not os.path.exists(B+'out12/w1t.pkl'):
    W=pd.read_pickle(B+'out/w1.pkl');W=W[(W.tv.astype(str)>='800000')];W.to_pickle(B+'out12/w1t.pkl')
W=pd.read_pickle(B+'out12/w1t.pkl');C=pd.read_pickle(B+'out/cen.pkl');C=C[~C.index.duplicated()] if C.index.name=='tv' or 'tv' not in C else C.drop_duplicates('tv').set_index('tv');W=W[W.tv.isin(C.index)];W['kp']=C.kp.reindex(W.tv).fillna(0).values;print(len(W),'towns')
nz=lambda s:re.sub(r'[^a-z]','',re.sub(r'\(.*?\)|\b(city|urban|town|cantt|cantonment|sadar|nagar|north|south|east|west|central|uttar|dakshin|purba|paschim)\b','',str(s).lower()))
BY=collections.defaultdict(list)
for i,n in N.items():
    if G[i] is not None and not re.search(r'\brural\b|gramin',n,re.I):BY[i[:2],nz(n)].append(i)
D=pd.read_pickle(B+'out12/doubt.pkl').set_index('i');rows=[]
T={}
for st in {i[:2] for i in N}:
    q=[i for i in N if i[:2]==st and G[i] is not None];T[st]=(shapely.STRtree([G[i] for i in q]),q)
ok=0
for r in W.sort_values('kp',ascending=False).itertuples():
    if r.kp<8000 or r.st not in T:continue
    k=nz(r.tv_name);c=BY.get((r.st,k),[])
    if not c:continue
    g=shapely.make_valid(r.g);c=[i for i in c if G[i].distance(g)<.25]
    if not c:continue
    tr,ids=T[r.st];L=sorted(((G[ids[j]].intersection(g).area/g.area,ids[j]) for j in tr.query(g)),reverse=True);inn=sum(a for a,i in L if i in c)
    if inn>=.5:ok+=1;continue
    rows.append((r.st,r.tv_name,int(r.kp),r.tv,c,round(inn,2),[(i,N[i],round(a,2),float(D.r.get(i,0))) for a,i in L[:3]],[float(D.r.get(i,0)) for i in c],round(min(G[i].distance(g) for i in c)*111,1)))
print('fine',ok,'not inside',len(rows))
pickle.dump(rows,open(B+'out12/town1.pkl','wb'))
for r in rows:print(*r[:3],r[4],[N[i] for i in r[4]],'inside',r[5],'its r',r[7],'km away',r[8],'| lies in',r[6])
