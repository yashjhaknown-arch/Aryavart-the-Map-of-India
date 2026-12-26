# the 2011 district of every seat, by the name in use so far -> out12/d11.pkl
import pickle,json,collections,pandas as pd,re,difflib
B='./'
M=pd.read_pickle(B+'out/w1.pkl')[['tv','pc11_s_id','pc11_d_id','dtname','stname','dt','st','x','y']]
O={g['properties']['i']:g['properties'] for g in json.load(open(B+'bak12/data/seats.json'))['objects']['ac']['geometries']}
c=pickle.load(open(B+'out12/pt13.pkl','rb'));C=pd.read_pickle(B+'out/cen.pkl');kp=C.kp.fillna(0).to_dict()
nm=M.groupby(['pc11_s_id','pc11_d_id']).dtname.agg(lambda s:s.dropna().mode().iloc[0] if s.notna().any() else None).to_dict()
m={q:(a,b) for q,a,b in zip(M.tv,M.pc11_s_id,M.pc11_d_id)};multi={q for q,n in M.groupby('tv').pc11_d_id.nunique().items() if n>1}
S=collections.defaultdict(collections.Counter)
for q,L in c.items():
    if q not in m or q in multi:continue
    z=sum(w for _,w in L) or 1
    for i,w in L:S[i][m[q]]+=kp.get(q,0)*w/z
# name of the 2011 district as the seats used it so far
f=lambda s:re.sub(r'[^a-z]','',str(s).lower());V=collections.defaultdict(collections.Counter)
for i,s in S.items():
    if i in O and sum(s.values())>0:V[s.most_common(1)[0][0]][O[i].get('d')]+=1
name={}
for k,v in V.items():
    a=nm.get(k);b=max(v,key=lambda x:(difflib.SequenceMatcher(None,f(a),f(x)).ratio()>.75,v[x]));name[k]=b
    if difflib.SequenceMatcher(None,f(a),f(b)).ratio()<.75:print('name?',k,a,dict(v))
D={};d=collections.Counter();ex=collections.defaultdict(list);n=0
for i,s in S.items():
    if i not in O or not sum(s.values()):continue
    k,v=s.most_common(1)[0];D[i]=(name[k],round(v/sum(s.values()),2));n+=1
    if name[k]!=O[i].get('d'):d[i[:2],name[k],O[i].get('d')]+=1;ex[i[:2],name[k],O[i].get('d')].append((i,O[i]['n'],D[i][1]))
print('seats',n,'with another 2011 district than so far',sum(d.values()))
for k,v in ex.items():print(k,v[:8])
pickle.dump(D,open(B+'out12/d11.pkl','wb'))
