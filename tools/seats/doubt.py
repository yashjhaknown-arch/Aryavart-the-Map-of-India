# seats whose village total does not fit the number of voters: hints at wrong outlines
import pickle,json,numpy as np,pandas as pd,collections
B='./'
P={g['properties']['i']:g['properties'] for g in json.load(open(B+'re12/data/seats.json'))['objects']['ac']['geometries']};N=pickle.load(open(B+'out12/ac_m.pkl','rb'))[0]
print('estimated',sum(1 for p in P.values() if p.get('e')),collections.Counter(i.split('-')[0] for i,p in P.items() if p.get('e')).most_common())
r=json.load(open('./site/data/rolls.json'))['s'];S,seats=pickle.load(open(B+'out/s3.pkl','rb'));R=pickle.load(open(B+'out12/link12.pkl','rb'));E={}
for st,L in R.items():
    for no,rows,_ in L:
        q=[o for o,k in rows if not o['by'] and o['el'] and 2008<=o['y']<=2026]
        if q:o=min(q,key=lambda o:abs(o['y']-2012));E[f'{st}-{no}']=(o['y'],o['el'])
rows=[]
for st in S:
    I=[i for i in P if i.split('-')[0]==st and i in E and i in N.index];x=np.array([N.p[i]/E[i][1] for i in I]);m=np.median(x)
    for i,v in zip(I,x):rows.append((st,i,P[i]['n'],round(v/m,2),P[i].get('e',0),round(N.p[i]),E[i]))
D=pd.DataFrame(rows,columns='st i n r e p el'.split());D.to_pickle(B+'out12/doubt.pkl');b=D[(D.r>1.4)|(D.r<.68)];print(len(D),'doubtful',len(b),b.groupby('st').size().to_dict())
