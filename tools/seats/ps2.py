# how well our seat outlines hold the polling stations of their own seat
import pickle,collections,numpy as np,shapely,re,sys
from shapely import STRtree
B='./'
R=pickle.load(open(B+'out12/ps.pkl','rb'));G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'));ix={p['i']:j for j,p in enumerate(pr)}
sid=np.array([ix.get(f'{r[0]}-{r[1]}',-1) for r in R]);P=np.array([(r[3],r[4]) for r in R])
print('stations of a seat we know',(sid>=0).sum(),collections.Counter(r[0] for r,s in zip(R,sid) if s<0))
# names must agree, otherwise the numbering differs
fl=lambda n:re.sub('[^a-z]','',re.sub(r'\(.*?\)','',n.lower()))
import difflib
nm=collections.defaultdict(collections.Counter)
for r,s in zip(R,sid):
    if s>=0:nm[int(s)][r[5].strip()]+=1
bad=[]
for j,c in nm.items():
    a=fl(c.most_common(1)[0][0]);b=fl(pr[j]['n']);q=difflib.SequenceMatcher(None,a,b).ratio()
    if q<.62 and a[:4]!=b[:4]:bad.append((pr[j]['i'],pr[j]['n'],c.most_common(1)[0][0],round(q,2)))
print('names differ',len(bad),collections.Counter(b[0][:2] for b in bad));print(bad[:40])
T=STRtree(G);pt=shapely.points(P);a,b=T.query(pt,predicate='intersects');hit=np.full(len(P),-1);
for i,j in zip(a,b):
    if hit[i]<0 or j==sid[i]:hit[i]=j
pickle.dump((sid,hit,P),open(B+'out12/ps2.pkl','wb'))
ok=(sid>=0)&(hit==sid);n=np.bincount(sid[sid>=0],minlength=len(G));k=np.bincount(sid[ok],minlength=len(G));f=np.divide(k,n,where=n>0,out=np.zeros(len(G)))
print('inside own outline',ok.sum()/(sid>=0).sum());st=collections.defaultdict(lambda:[0,0])
for s,o in zip(sid,ok):
    if s>=0:c=st[pr[s]['i'][:2]];c[0]+=1;c[1]+=o
print({s:round(v[1]/v[0],3) for s,v in sorted(st.items(),key=lambda x:x[1][1]/x[1][0])})
H=[j for j in range(len(G)) if n[j]>20];print('seats with stations',len(H),'share of own stations inside: below .3',sum(f[j]<.3 for j in H),'.3-.5',sum(.3<=f[j]<.5 for j in H),'.5-.7',sum(.5<=f[j]<.7 for j in H),'.7-.85',sum(.7<=f[j]<.85 for j in H),'.85+',sum(f[j]>=.85 for j in H))
print([(pr[j]['i'],pr[j]['n'],round(float(f[j]),2),int(n[j])) for j in sorted(H,key=lambda j:f[j])[:60]])
