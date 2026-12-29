# cand.py YEAR: Lok Sabha 2019 and 2024, the booths of each seat against the official machine votes of every candidate → raw/cand<YEAR>.pkl
import json,os,pickle,re,sys,collections,numpy as np
SRC=os.environ.get('SRC','')
from rapidfuzz import fuzz,process
B='work/';Y=int(sys.argv[1])
ST=dict(ap='Andhra Pradesh',ar='Arunachal Pradesh',br='Bihar',cg='Chhattisgarh',ch='Chandigarh',dl='Delhi',dn='Dadra',ga='Goa',gj='Gujarat',hp='Himachal Pradesh',hr='Haryana',jh='Jharkhand',jk='Jammu',ka='Karnataka',kl='Kerala',la='Ladakh',ld='Lakshadweep',mh='Maharashtra',ml='Meghalaya',mn='Manipur',mp='Madhya Pradesh',mz='Mizoram',nl='Nagaland',od='Odisha',pb='Punjab',py='Puducherry',rj='Rajasthan',sk='Sikkim',tn='Tamil Nadu',tr='Tripura',ts='Telangana',uk='Uttarakhand',up='Uttar Pradesh',wb='West Bengal',an='Andaman And Nicobar Islands')
ST['as']='Assam'
low=lambda s:' '.join(re.sub('[^a-z0-9 ]',' ',str(s).lower()).split())
O=collections.defaultdict(lambda:collections.defaultdict(list))
for r in json.load(open(B+f'more/ls24c/j{Y}.json'))['result']['records']:
    if low(r['candidate_name']) in('nota','none of the above'):continue
    O[r['state_name'].strip()][r['pc_name'].strip()].append((low(r['candidate_name']),r['party_name'],int(r['votes_secured_general'] or 0),int(r['votes_secured_postal'] or 0)))
OUT={};NA=[]
for st,sn in ST.items():
    try:R=pickle.load(open(B+f'booth/raw/{SRC}{st}{Y}.pkl','rb'))
    except FileNotFoundError:continue
    P={p:v for s in O if low(s).startswith(low(sn)) or sn=='Odisha' and s=='Orissa' or sn=='Delhi' and 'Delhi' in s or sn=='Dadra' and 'Daman' in s for p,v in O[s].items()}
    if not P:print(st,'no official seats',[s for s in O][:3]);continue
    names={p:[c[0] for c in v] for p,v in P.items()}
    for q,x in enumerate(R):
        cs=[low(c[0]) for c in x['c']];S=np.array(x['v'],float).sum(0);big=[cs[j] for j in np.argsort(-S)[:12] if cs[j]]
        if not big:continue
        sc={p:np.mean([max((fuzz.token_sort_ratio(a,b) for b in n),default=0) for a in big]) for p,n in names.items()};p=max(sc,key=sc.get)
        m={};used=set()
        twice={a for a in cs if cs.count(a)>1}|{b for b in names[p] if names[p].count(b)>1}
        for s,j,i in sorted(((fuzz.token_sort_ratio(a,b)+(.1*fuzz.token_sort_ratio(low(x['c'][j][1]),low(P[p][i][1])) if a in twice or b in twice else 0),j,i) for j,a in enumerate(cs) for i,b in enumerate(names[p])),reverse=True):
            if s<62 or j in m or i in used:continue
            m[j]=i;used.add(i)
        d=OUT.setdefault((st,p),dict(of=P[p],seg=[]));d['seg'].append((q,x['n'],round(float(sc[p]),1),m,len(cs)-len(m)))
        if sc[p]<80:NA.append((st,x['n'],p,round(float(sc[p]))))
pickle.dump(OUT,open(B+f'booth/raw/cand{Y}.pkl','wb'),4);print(Y,'seats',len(OUT),'segments',sum(len(d['seg']) for d in OUT.values()),'weak match',len(NA),NA[:12],'columns without a name',sum(s[4] for d in OUT.values() for s in d['seg']))
