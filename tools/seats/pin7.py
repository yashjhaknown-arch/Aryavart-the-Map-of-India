# the lookup file of the PIN search: place, district, middle, and the seats in it with their share
import pickle,collections,json,re,sys,os,numpy as np
from shapely.geometry import shape,Point
from shapely import STRtree,make_valid
sys.path.insert(0,'.');import pk
G,pr=pickle.load(open('out12/acgeo.pkl','rb'));A={}
for k in range(4):A.update(pickle.load(open(f'out12/pin5_{k}.pkl','rb')))
PSN={}
for k in range(4):PSN.update(pickle.load(open(f'out12/pin5b_{k}.pkl','rb')))
_sid=pickle.load(open('out12/ps2.pkl','rb'))[0];_n=np.bincount(_sid[_sid>=0],minlength=len(pr));_st=np.array([q['i'].split('-')[0] for q in pr]);_md={a:np.median(_n[(_st==a)&(_n>0)]) if ((_st==a)&(_n>0)).any() else 0 for a in set(_st)}
BLIND={j for j in range(len(pr)) if _n[j]<.2*_md[_st[j]] or _st[j] in('as','jk','nl','la')};print('seats without stations',len(BLIND))
Z=pickle.load(open('out12/pin.pkl','rb'));keep,none,far,C=pickle.load(open('out12/pin2.pkl','rb'));R=Z['R'];P=Z['P'];by=collections.defaultdict(list)
for i,r in enumerate(R):by[r[0]].append(i)
code=lambda j:pr[j]['i'].rsplit('-',1)
def cl(n):
    n=re.sub(r'\s+',' ',n).strip();n=re.sub(r'\bG\.?\s?P\.?\s?O\.?(?!\w)','GPO',n);n=re.sub(r'\s*\((?:[^)]*)\)\s*$','',n);n=re.sub(r'[\s.]*\b(?:H\.?\s?O|S\.?\s?O|B\.?\s?O|P\.?\s?O|M\.?D\.?G|HPO|EDSO|EDBO|TSO|NDSO|LSG|HSG)\.?\s*$','',n,flags=re.I).strip(' .,-');n=re.sub(r'\s*\((?:[^)]*)\)\s*$','',n)
    n=re.sub(r"[A-Za-z][A-Za-z']*",lambda m:m[0] if not(m[0].isupper() and len(m[0])>4) else m[0].title(),n) if n!='GPO' else n
    if n.isupper() and n!='GPO' and len(n)>3 and '.' not in n:n=n.title()
    return n.replace('Kolkatta','Kolkata')
ti=lambda s:' '.join(w if '.' in w else {'AND':'and','OF':'of','THE':'the','NTR':'NTR','SPSR':'SPSR','YSR':'YSR'}.get(w,w.capitalize()) for w in re.sub(r'\s+',' ',s).strip().split(' '))
rec=[];cn=collections.Counter()
for i,(o,S,c,area,bb) in A.items():
    p=o['pincode'];I=[j for j in by.get(p,[]) if P[j][0]>60 and bb[0]-.01<=P[j][0]<=bb[2]+.01 and bb[1]-.01<=P[j][1]<=bb[3]+.01 and Z['ac'][j]>=0]
    # where its post offices stand counts as much as the area, once there are enough of them
    w=collections.Counter();t=sum(x for x,_ in S)
    for x,j in S:w[j]+=x/t
    if I and S:
        oc=collections.Counter(int(Z['ac'][j]) for j in I);few=sum((PSN.get(p) or {}).values())<3;new={j for j in oc if j not in w and few};cn['seat of the office, outside the drawn area']+=bool(new);oc={j:v for j,v in oc.items() if j in w or few};n=sum(oc.values());l=(.65 if not new or area*11600>15 else 1.6)*n/(n+2) if n else 0
        w=collections.Counter({j:(1-l)*w.get(j,0)+l*oc.get(j,0)/max(1,n) for j in set(w)|set(oc)})
        if n>=4:w=collections.Counter({j:v for j,v in w.items() if oc.get(j) or v>=.2})
    # best of all: the polling stations inside the area, each with its official seat number
    pc=PSN.get(p) or {};n=sum(pc.values())
    if n>=3:
        l=n/(n+3);pc={j:v for j,v in pc.items() if v/n>=.06};n2=sum(pc.values());old=w;f=sum(v for j,v in old.items() if j in BLIND and v>=.1);w=collections.Counter({j:old[j] if j in BLIND else (1-l)*old.get(j,0)+l*(1-f)*pc.get(j,0)/n2 for j in set(old)|set(pc)});t=max(t,.5);cn['by polling stations']+=1
        if max(old,key=old.get,default=None)!=max(w,key=w.get):cn['first seat changed']+=1
    q=w.most_common()
    if q:
        st=code(q[0][0])[0];q=[(j,v) for j,v in q if code(j)[0]==st or v>.3];st=code(q[0][0])[0];q=[(j,v) for j,v in q if code(j)[0]==st];T=sum(v for _,v in q);q=[(j,v/T) for j,v in q];q=[a for a in q if a[1]>=.1][:4] or q[:1]
        if t<.25:cn['little cover']+=1;q=[]
    m=[j for j in by.get(p,[]) if R[j][2]=='HO'] or [j for j in by.get(p,[]) if R[j][2]=='PO' and R[j][3]] or [j for j in by.get(p,[]) if R[j][2]=='PO'];dn=cl(o['officename']);nm=[cl(R[j][1]) for j in m];name=dn if dn in nm or not nm else nm[0]
    if not name:name=dn or p
    dc=collections.Counter(R[j][4] for j in by.get(p,[])).most_common(1);d=ti(dc[0][0]) if dc else o['district'].split(',')[0].strip()
    s=[]
    if q:s=[(code(j)[0],int(code(j)[1]),max(1,min(10,round(v*10)))) for j,v in q]
    rec.append([p,name,d,c,s,o['state']])
rec.sort()
json.dump(rec,open('out12/pins.json','w'));print(len(rec),cn,'no seat',sum(1 for r in rec if not r[4]),collections.Counter(r[5] for r in rec if not r[4]).most_common(12));print(collections.Counter(len(r[4]) for r in rec))
for p in('110001','400001','400053','560001','700001','600004','500001','462001','302001','641001','160017','744101','682555','194101','737101','403001','201301','396210','396230','362520'):
    r=[r for r in rec if r[0]==p];print(p,r and r[0])
