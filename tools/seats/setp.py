# population of the seats whose outline changed, from the villages and towns inside the corrected outline -> re13/data/seats.json, out12/pt_n.pkl
import pickle,json,collections,numpy as np,pandas as pd
B='./';a=pickle.load(open(B+'out/pt.pkl','rb'));b=pickle.load(open(B+'out12/pt_m.pkl','rb'));c=dict(a);c.update(b);pickle.dump(c,open(B+'out12/pt_n.pkl','wb'));print('places',len(a),len(b),len(c))
D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');K=D.kp.fillna(0).to_dict()
S=collections.Counter();U=collections.Counter();O=collections.Counter()
for q,l in c.items():
    z=sum(w for _,w in l) or 1
    for i,w in l:
        S[i]+=K.get(q,0)*w/z
        if q>='800000':U[i]+=K.get(q,0)*w/z
for q,l in a.items():
    z=sum(w for _,w in l) or 1
    for i,w in l:O[i]+=K.get(q,0)*w/z
t=json.load(open(B+'re13/data/seats.json'));G=t['objects']['ac']['geometries'];P={g['properties']['i']:g['properties'] for g in G};old={i:dict(p) for i,p in P.items()};T=pickle.load(open(B+'out12/fix.pkl','rb'))
sh={'pb-115','mh-136','mh-137','up-84','mp-41','rj-153','mh-141'};near={i for i,v in T.items() if any(x in sh or x=='shift' for x in v)};mend=['jh-2','jh-5','jh-3','jh-76','jh-59','jh-20','jh-57','jh-12','jh-16','jh-14','jh-70','jh-33','jh-4','jh-32','rj-17','ar-25','mn-7','mn-22','mn-24']
E=pd.read_pickle(B+'out12/doubt.pkl').set_index('i');ex={}
for st,g in E.groupby('st'):
    m=np.median([p/e[1] for p,e in zip(g.p,g.el)])
    for i in g.index:ex[i]=E.el[i][1]*m
SU=collections.Counter();N=collections.Counter()
for i,p in P.items():
    if p.get('p'):SU[i.split('-')[0]]+=p['p'];N[i.split('-')[0]]+=1
AV={}
for i,p in P.items():# state average as used for the figures on the map
    if p.get('p') and p.get('v') is not None and abs(p['v'])<60:AV.setdefault(i.split('-')[0],[]).append(p['p']/(1+p['v']/100))
AV={k:float(np.median(v)) for k,v in AV.items()}
ch=[]
for i in sorted((set(T)-near)|set(mend)):
    p=P[i];s=S[i];r0=(p.get('p') or 0)/ex[i] if i in ex else None;r1=s/ex[i] if i in ex else None;d=abs(s/(p.get('p') or 1)-1)
    if d<.005:continue
    good=r1 is None or .62<r1<1.45 or abs(np.log(r1))<abs(np.log(r0))
    # big towns shared by several seats stay with the figures they have
    if i[:2]=='mn' or not good:print('kept',i,p['n'],p.get('p'),'villages say',round(s),'voters fit',r0 and round(r0,2),r1 and round(r1,2));continue
    ch.append(i);st=i.split('-')[0];p.update(p=int(round(s)),u=round(100*U[i]/s,1),v=round(100*(s/AV[st]-1)));
    if p.get('e'):p.pop('e')
    print(i,p['n'],old[i]['p'],'e' if old[i].get('e') else '','->',p['p'],'v',old[i]['v'],'->',p['v'],'| voters fit',round(r0,2),'->',round(r1,2))
for st in sorted({i.split('-')[0] for i in ch}):
    s=sum(p['p'] for i,p in P.items() if i.split('-')[0]==st and p.get('p'));print(st,'state total before',SU[st],'after',s,'avg used',round(AV[st]),'mean',round(SU[st]/N[st]))
pickle.dump(ch,open(B+'out12/ch.pkl','wb'));json.dump(t,open(B+'re13/data/seats.json','w'),separators=(',',':'),ensure_ascii=False);print(len(ch))
