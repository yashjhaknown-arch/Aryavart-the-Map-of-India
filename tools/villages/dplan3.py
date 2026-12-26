import json,pickle,collections,pandas as pd,re,numpy as np      # which places go to another district: the list of moves -> out12/moves.pkl
from scipy.spatial import cKDTree
B='./';exec(open('../tools/villages/dplan2.py').read().split("f=lambda s:")[0]);names=pickle.load(open(B+'out12/dnames.pkl','rb'))
NEWD={'Markapuram','Polavaram','Bichom','Keyi Panyor','Tamulpur','Khairagarh-Chhuikhadan-Gandai','Manendragarh-Chirmiri-Bharatpur(M C B)','Mohla-Manpur-Ambagarh Chouki','Sakti','Sarangarh-Bilaigarh','Outer North','Kushavati','Vav-Tharad','Hansi','Changthang','Drass','Nubra','Sankoo','Sham','Zanskar','MAUGANJ','Maihar','Pandhurna','Chumoukedima','Meluri','Niuland','Shamator','Tseminyu','Balotra','Beawar','Deeg','Didwana-Kuchaman','Khairthal-Tijara','Kotputli-Behror','Phalodi','Salumbar','Pakyong','Soreng'}
T={k:v[0] for k,v in names.items() if k[1] not in NEWD and k not in {('jk','S.A.S Nagar'),('ts','Ntr'),('ap','Khammam'),('ap','Bhadradri Kothagudem')}};T['gj','Gir Somnath']='gj-gir-somnath';T['jk','Srinagar']='jk-srinagar';print('LGD names used',len(T))
q['to']=[T.get((a,b)) if isinstance(b,str) and b else None for a,b in zip(q.st,q.lg)];newd=np.array([b in NEWD for b in q.lg])
kn=q[q.to.notna()|newd].copy();kn['t2']=kn.to.where(kn.to.notna(),kn.s)
sd=kn.groupby('sd').t2.agg(lambda x:(x.value_counts().index[0],x.value_counts(normalize=True).iloc[0],len(x))).to_dict();tr={}
for key in('sd','D'):
    for k,g in kn.groupby(key):tr[key,k]=(cKDTree(np.c_[g.x*.92,g.y]),g.t2.values)
how=[];to=[]
for r in q.itertuples():
    if isinstance(r.to,str):to.append(r.to);how.append('list');continue
    if r.lg in NEWD:to.append(r.s);how.append('new district');continue
    a=sd.get(r.sd)
    if a and a[2]>=3 and a[1]>=.9:to.append(a[0]);how.append('sub-district');continue
    k=('sd',r.sd) if a and a[2]>=3 else ('D',r.D)
    if r.D in('000','nan') or k not in tr:to.append(r.s);how.append('?');continue
    d,i=tr[k][0].query([r.x*.92,r.y]);to.append(tr[k][1][i]);how.append(k[0]+' nearest')
q['to']=to;q['how']=how;m=q[q.to!=q.s].copy()
# must lie at the edge of the district it goes to
base=q[q.to==q.s];tree={s:cKDTree(np.c_[g.x*.92,g.y]) for s,g in base.groupby('s')};m['km']=[tree[t].query([x*.92,y])[0]*111 if t in tree else 0 for t,x,y in zip(m.to,m.x,m.y)];m['pop']=[int(kp.get(t,0)) for t in m.tv]
print(len(m),m.how.value_counts().to_dict(),'states',m.st.value_counts().to_dict());print('far away',(m.km>12).sum(),m[m.km>12].sort_values('pop',ascending=False)[['tv','tv_name','s','to','how','km','pop']].head(25).to_string())
print(m[m.km<=12].sort_values('pop',ascending=False)[['tv','tv_name','s','to','how','km','pop']].head(60).to_string());c=m[m.km<=12].groupby(['s','to']).size().sort_values(ascending=False);print(len(c),c.head(40).to_dict())
m.drop(columns=['g'],errors='ignore').to_pickle(B+'out12/dplan.pkl')
# ---- second part: Chennai as widened in 2018, Delhi left alone, and clusters grown from the places already right
CH={'Pallikaranai','Perungudi','Madippakkam','Sholinganallur','Neelankarai','Palavakkam','Oggiyamduraipakkam','Injambakkam','Meenambakkam','Nandambakkam','Semmanjeri','Uthandi','Jalladampet','Kottivakkam','Mugalivakkam','Manapakkam','Alandur','Puzhithivakkam','Ullagaram-Puzhithivakkam','Muliyar','Moulivakkam'}
i=(q.st=='tn')&(q.s=='tn-chennai')&(q.how!='list');q.loc[i,'to']='tn-chennai'
i=(q.st=='tn')&q.D.isin(['602','604'])&q.tv_name.astype(str).str.replace(r'\s*\(.*','',regex=True).isin(CH);print('to Chennai',q[i][['tv','tv_name','s','to']].values.tolist());q.loc[i,'to']='tn-chennai'
i=q.st=='dl';q.loc[i,'to']=q.s[i]
XY=np.c_[q.x*.92,q.y];S=q.s.values.astype(object);TO=q.to.values.astype(object);cur=S.copy();ix=np.where(S!=TO)[0];left=set(ix);T0=cKDTree(XY);nb=T0.query(XY[ix],k=25);NB={a:(d,j) for a,d,j in zip(ix,*nb)};rd=0
while True:
    ok=[a for a in left if any(cur[j]==TO[a] and d*111<4.5 for d,j in zip(*NB[a]) if j!=a)]
    if not ok:break
    for a in ok:cur[a]=TO[a]
    left-=set(ok);rd+=1
# single stray points: fewer than two of the twelve nearest go with it, and a place of its old district lies all round
stray=[a for a in ix if cur[a]==TO[a] and sum(cur[j]==TO[a] for j in NB[a][1][1:13])<1]
for a in stray:cur[a]=S[a]
mv=[a for a in ix if cur[a]!=S[a]];q['new']=cur;print('rounds',rd,'moves',len(mv),'left out, too far',len(left),'strays',len(stray));big=q.iloc[list(left)].assign(pop=lambda x:[int(kp.get(t,0)) for t in x.tv]).sort_values('pop',ascending=False);print(big[['tv','tv_name','s','to','how','pop']].head(30).to_string())
# a town with an own outline that is still among strangers
R=q.iloc[mv].copy();R['pop']=[int(kp.get(t,0)) for t in R.tv];print('districts touched',len(set(R.s)|set(R.new)),'people',R['pop'].sum(),'towns',(R.tv>='800000').sum())
pickle.dump([(a,b,c) for a,b,c in zip(R.tv,R.s,R.new)],open(B+'out12/moves.pkl','wb'));c=R.groupby(['s','new']).size().sort_values(ascending=False);print(c.head(12).to_dict())
# ---- third part: large places, by their outlines
import shapely,time;t0=time.time();lf=sorted(left);tg={TO[a] for a in lf};near=set()
for a in lf:near|=set(T0.query_ball_point(XY[a],.3)) if len(near)<4e5 else set()
need=[j for j in near if cur[j] in tg or j in left];tv=q.tv.values;want=set(tv[need]);M=pd.read_pickle(B+'out/w1.pkl')[['tv','g']];M=M[M.tv.isin(want)].drop_duplicates('tv').set_index('tv').g;print('outlines',len(M),round(time.time()-t0))
by=collections.defaultdict(list)
for j in need:
    if tv[j] in M.index:by[cur[j]].append(j)
g_=lambda j:shapely.make_valid(M[tv[j]]);n0=len(left)
for rd in range(6):
    add=[]
    for a in sorted(left):
        if tv[a] not in M.index:continue
        c=[j for j in by[TO[a]] if abs(XY[j]-XY[a]).max()<.35]
        if not c:continue
        g=g_(a);d=shapely.distance(g,np.array([M[tv[j]] for j in c],object)).min()*111
        if d<.6:add.append(a)
    for a in add:cur[a]=TO[a];left.discard(a);by[TO[a]].append(a)
    print('round',rd,len(add),round(time.time()-t0))
    if not add:break
mv=[a for a in ix if cur[a]!=S[a]];R=q.iloc[mv].copy();R['new']=cur[mv];R['pop']=[int(kp.get(t,0)) for t in R.tv];big=q.iloc[sorted(left)].assign(pop=lambda x:[int(kp.get(t,0)) for t in x.tv]).sort_values('pop',ascending=False);print('still left out',len(big));print(big[['tv','tv_name','s','to','how','pop']].head(24).to_string());print('MOVES',len(R),'districts touched',len(set(R.s)|set(R.new)),'people',R['pop'].sum(),'towns',(R.tv>='800000').sum())
pickle.dump([(a,b,c) for a,b,c in zip(R.tv,R.s,R.new)],open(B+'out12/moves.pkl','wb'))
