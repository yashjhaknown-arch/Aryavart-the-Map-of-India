# the candidates of the second open source, first three of every contest -> out12/ae.pkl
import pandas as pd,pickle,re,collections,sys
B='.';sys.path.insert(0,B)
from same12 import same,norm
z=pd.read_csv(B+'/dl/sameerumralkar__india-lok-sabha-results/data/ae_candidates.csv.gz',low_memory=False,usecols=['year','state','ac_no','ac_name','candidate','party','votes','rank','won'])
z=z[z['rank']<=3];z['state']=z.state.str.replace(' ','_')
print(sorted(z.state.unique()))
G={}
for r in z.itertuples():G.setdefault((r.state,int(r.year),int(r.ac_no)),[]).append(r)
CON=pickle.load(open(B+'/out/con.pkl','rb'));print(sorted({c['st'] for c in CON}-set(z.state.unique())))
S=collections.defaultdict(lambda:[0,0,0,0]);ex=collections.defaultdict(list);sk=lambda a:' '.join(sorted(norm(re.sub('[^a-z]','',w)) for w in str(a).lower().replace('.',' ').split() if len(w)>2))
for c in CON:
    if c['by']:continue
    g=G.get((c['st'],c['y'],c['no']))
    if not g:continue
    w=max(g,key=lambda r:(r.won,-r.rank));s=S[c['st'],c['y']];s[0]+=1
    a=c['c'][0]
    if not same(c['name'],w.ac_name) and norm(re.sub('[^a-z]','',c['name'].lower()))!=norm(re.sub('[^a-z]','',str(w.ac_name).lower())):s[1]+=1;ex[c['st'],c['y']].append((c['no'],c['name'],w.ac_name))
    if abs(a[2]-w.votes)>max(30,.03*max(a[2],1)):s[2]+=1
    if len(set(sk(a[0]).split())&set(sk(w.candidate).split()))==0:s[3]+=1
print('state year seats | other seat name | other votes | other winner');n=0
for k,v in sorted(S.items()):
    if v[1]>.15*v[0]+1 or v[2]>.12*v[0]+1 or v[3]>.1*v[0]+1:print(*k,v,ex[k][:3])
pickle.dump({k:[(r.candidate,r.party,r.votes,r.rank,r.won,r.ac_name) for r in v] for k,v in G.items()},open(B+'/out12/ae.pkl','wb'))
