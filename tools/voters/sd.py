# district of every assembly seat -> seat_district.json
import json,collections
from shapely.geometry import shape
from shapely.strtree import STRtree
o=json.load(open('geo_dump.json'))
def g(x):
    s=shape({'type':x[2],'coordinates':x[3]});return s if s.is_valid else s.buffer(0)
D=[(x[0],x[1],g(x)) for x in o['lo']];T=STRtree([d[2] for d in D]);out={};low=[]
for x in o['ac']:
    s=g(x);best=[]
    for i in T.query(s):
        if D[i][1]!=x[1] and not(x[1]=='jk' and D[i][1]=='la'):continue
        a=s.intersection(D[i][2]).area
        if a>0:best.append((a/s.area,D[i][0]))
    best.sort(reverse=True)
    if not best:
        i=int(T.nearest(s));best=[(0,D[i][0])];low.append((x[0],'none'))
    out[x[0]]=best[0]
    if best[0][0]<.6:low.append((x[0],round(best[0][0],2),best[0][1]))
json.dump({k:v[1] for k,v in out.items()},open('seat_district.json','w'))
c=collections.Counter(v[1] for v in out.values());print(len(out),'districts with a seat',len(c),'of',len(D),'seats under 60%',len(low),low[:12]);print('without',[d[0] for d in D if d[0] not in c][:60])
