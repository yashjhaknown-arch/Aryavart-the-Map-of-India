# adds the institutes, each with its district, to data/life.json
import json,sys
B='work/';sys.path.insert(0,'tools/development')
from topo import feats
from shapely.geometry import Point
I=json.load(open(B+'more/inst.json'));I.append(['NIT','National Institute of Technology, Arunachal Pradesh','Jote','Arunachal Pradesh','2010',93.4640,27.0418])
# places that were wrong or missing in Wikidata, looked up on OpenStreetMap; the last three stay without a mark
FIX={('NIT','Rourkela'):(84.9067,22.2502),('NIT','Cuncolim'):(74.0146,15.1678),('IIIT','Sonipat'):(77.1510,28.9895),('IIIT','Ranchi'):(85.2919,23.2960)}
for r in I:
    if (r[0],r[2]) in FIX:r[5],r[6]=FIX[(r[0],r[2])]
NOPOS=[[1,'Indian Institute of Management, Shillong','Shillong',2007,None,None,'d-ml-east-khasi-hills'],[1,'Indian Institute of Management, Guwahati','Guwahati',2026,None,None,'as'],[3,'Dr. B. R. Ambedkar National Institute of Technology, Jalandhar','Jalandhar',1987,None,None,'d-pb-jalandhar']]
D=[(p['i'],g) for p,g in feats('work/local.json')];T=['IIT','IIM','AIIMS','NIT','IIIT','IISER'];O=[]
for t,n,c,s,y,x,la in I:
    P=Point(x,la);h=[i for i,g in D if g.contains(P)] or [min(D,key=lambda q:q[1].distance(P))[0]]
    O.append([T.index(t),n,c,int(y) if str(y).isdigit() else 0,round(x,4),round(la,4),h[0]])
O+=NOPOS;O.sort(key=lambda r:(r[0],r[3]));p='data/life.json';d=json.load(open(p));d['i']=O;json.dump(d,open(p,'w'),separators=(',',':'))
print(len(O),[r for r in O if r[2] in('Rourkela','Cuncolim','Sonipat','Ranchi','Shillong','Jalandhar')])
