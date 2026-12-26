# district of every seat: today's (most of its people), and the one of 2011 where that was another; only redrawn states change -> re13/data/seats.json
import json,pickle,collections,pandas as pd,sys,shapely,difflib,re
B='./';sys.argv=['x',B,B+'re13'];sys.path.insert(0,B);import relab
from w10a import polys
F=B+'re13/data/seats.json';t=json.load(open(F));A=t['objects']['ac']['geometries'];P={g['properties']['i']:g['properties'] for g in A};G=dict(zip(P,polys(t,A)))
O={g['properties']['i']:g['properties'] for g in json.load(open(B+'bak12/data/seats.json'))['objects']['ac']['geometries']};S1={g['properties']['i']:g['properties'] for g in json.load(open(B+'bak12s1/data/seats.json'))['objects']['ac']['geometries']}
l=json.load(open(B+'out/local13.json'));o=l['objects']['d']['geometries'];DG=[shapely.make_valid(x) for x in polys(l,o)];X=pickle.load(open(B+'out/didx13.pkl','rb'));dk=[g['properties']['d'] for g in o];nm={s:X[s]['n'] for s in dk};T=shapely.STRtree(DG)
K=pickle.load(open(B+'out/key13.pkl','rb'));W=collections.defaultdict(set)
for s,(tv,_) in K.items():
    for q in tv:
        if q and q!='000000':W[q].add(s)
c=pickle.load(open(B+'out12/pt13.pkl','rb'));kp=pd.read_pickle(B+'out/cen.pkl').kp.fillna(0).to_dict();S=collections.defaultdict(collections.Counter);mix=collections.Counter()
for q,L in c.items():
    if q not in W:continue
    z=sum(w for _,w in L) or 1
    for i,w in L:
        v=kp.get(q,0)*w/z
        if len(W[q])==1:S[i][next(iter(W[q]))]+=v
        else:mix[i]+=v
src=open('../tools/seats/dnow.py').read();exec(re.search(r'^FIX=.*$',src,re.M)[0]);src=open('../tools/seats/dset.py').read();exec(re.search(r'^SP=.*$',src,re.M)[0]);exec(re.search(r'^NI=.*$',src,re.M)[0])
D11=pickle.load(open(B+'out12/d11.pkl','rb'));ST=pickle.load(open(B+'out12/p13.pkl','rb'))[2]
f=lambda s:re.sub(r'[^a-z]','',re.sub(r'\bdistrict\b','',str(s).lower()));out={};kind=collections.Counter();low=[];ch=[]
AR={i:collections.Counter({dk[x]:G[i].intersection(DG[x]).area/G[i].area for x in T.query(G[i]) if dk[x][:2]==i[:2]}) for i in P if i.split('-')[0] in ST}
of={f'dl-{n}':d for d,L in relab.DELHI.items() for n in L}
for i,p in P.items():
    st=i.split('-')[0]
    if st not in ST:out[i]=(S1[i].get('d'),S1[i].get('o'));continue
    if st=='dl':out[i]=(of[i],None);continue
    s=S[i];n=sum(s.values());old=O[i].get('d');b=FIX.get(i,old)
    if i in D11 and D11[i][1]>=.5 and n>.5*(n+mix[i]):b=D11[i][0]
    ok=0;a=AR[i]
    if n and n>mix[i]*1.5:
        k,v=s.most_common(1)[0];sh=v/n;ok=sh>.5 or a.get(k,0)>=.35
        if ok:kind['people']+=1
    if not ok:k,sh=a.most_common(1)[0];kind['area']+=1
    # a near tie stays where the election office has the seat
    q=next((x for x in nm if x[:2]==st and nm[x]==S1[i].get('d')),None)
    if q and q!=k and sh<.6 and (AR[i].get(q,0)>.5 or s.get(q,0)>.35*n>0) and i not in('mn-13','hr-78','mn-9','mn-10','mn-11','mn-12','mn-20','jh-12'):k=q;b=S1[i].get('o')
    if S1[i].get('d') in('South 24 Parganas','North 24 Parganas','Mumbai Suburban') and nm[k] in('Kolkata',):out[i]=(S1[i]['d'],None);continue
    if sh<.55:low.append((i,p['n'],nm[k],round(sh,2),[(nm[x],round(v,2)) for x,v in a.most_common(2)],S1[i].get('d')))
    a=nm[k]
    if i=='cg-84':b=None
    if a=='Kolkata' and b in('South 24 Parganas','North 24 Parganas') or st=='mh' and b=='Mumbai Suburban':a,b=b,None
    x,y=f(a),f(b);same=not b or x==y or difflib.SequenceMatcher(None,x,y).ratio()>.8 and abs(len(x)-len(y))<=3
    if not same and not(b in SP or f'{b}|{a}' in SP):b=NI.get(b,b)
    else:b=None
    out[i]=(a,b if b!=a else None)
for i,(a,b) in out.items():
    if (a,b)!=(S1[i].get('d'),S1[i].get('o')):ch.append((i,P[i]['n'],(S1[i].get('d'),S1[i].get('o')),(a,b)))
    P[i]['d']=a
    if b:P[i]['o']=b
    else:P[i].pop('o',None)
print(kind,'changed',len(ch));z=collections.defaultdict(list)
for i,n,a,b in ch:z[i[:2]].append(f"{i[3:]} {n}: {a[0]}{'<'+a[1] if a[1] else ''} -> {b[0]}{'<'+b[1] if b[1] else ''}")
for k,v in z.items():print(k,len(v),' | '.join(v))
print('close',len(low),low);L={nm[s] for s in nm};print('not on the district map',collections.Counter(p['d'] for p in P.values() if p.get('d') not in L));json.dump(t,open(F,'w'),ensure_ascii=False,separators=(',',':'))
