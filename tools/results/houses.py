# the make-up of every House as elected, by party: Lok Sabha since 1952, each state's assembly since 1967
import pickle,collections,sys,os,json
sys.path.insert(0,'.');import pk
from fam import fam
N={'Andhra_Pradesh':'ap','Arunachal_Pradesh':'ar','Assam':'as','Bihar':'br','Chhattisgarh':'cg','Delhi':'dl','Goa':'ga','Goa_Daman_&_Diu':'ga','Gujarat':'gj','Haryana':'hr','Himachal_Pradesh':'hp','Jammu_&_Kashmir':'jk','Jharkhand':'jh','Karnataka':'ka','Mysore':'ka','Kerala':'kl','Madhya_Pradesh':'mp','Madras':'tn','Maharashtra':'mh','Manipur':'mn','Meghalaya':'ml','Mizoram':'mz','Nagaland':'nl','Odisha':'od','Puducherry':'py','Punjab':'pb','Rajasthan':'rj','Sikkim':'sk','Tamil_Nadu':'tn','Telangana':'ts','Tripura':'tr','Uttar_Pradesh':'up','Uttarakhand':'uk','West_Bengal':'wb'}
C=pickle.load(open('out12/con12.pkl','rb'));T=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
for c in C:
    s=N.get(c['st'])
    if c['by'] or not s or c['y']<1967:continue
    k=(c['y'],c['m'])
    for a,p,v in c['c'][:c['s']]:T[s][k][fam(p,c['y'],s)]+=1
H=pickle.load(open('out12/houses.pkl','rb'))
for y,v in H.items():
    if y<2026:T['in'][y,0].update(v)
cnt=collections.Counter()
for s in T.values():
    for v in s.values():cnt.update(v)
P=[p for p,_ in cnt.most_common()];ix={p:i for i,p in enumerate(P)}
o={'p':P}
for s in sorted(T):
    R=[];K=sorted(T[s]);tw=collections.Counter(y for y,m in K)
    for k in K:
        v=T[s][k];R.append([k[0],k[1] if tw[k[0]]>1 else 0]+[z for p,n in sorted(v.items(),key=lambda x:(-x[1],x[0])) for z in(ix[p],n)])
    o[s]=R
pk.save('./site/data/houses.json',o);print(os.path.getsize('./site/data/houses.json'),len(P));print([r[0] for r in o['in']]);print([(r[0],r[1],P[r[2]],r[3]) for r in o['br']]);print([(r[0],P[r[2]],r[3],P[r[4]],r[5]) for r in o['tn']])
