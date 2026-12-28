import pickle,sys,collections,json,struct
import numpy as np
from shapely import from_wkb, points, prepare, contains_xy
from shapely.geometry import shape
R=pickle.load(open(sys.argv[1],'rb'))
def tag(r): 
    t=r['source_tags']; return dict(t) if t else {}
C=collections.Counter()
W=[];M=[]
for r in R:
    b=r['bbox']; x=(b['xmin']+b['xmax'])/2; y=(b['ymin']+b['ymax'])/2; t=tag(r)
    if r['class']=='generator':
        s=t.get('generator:source') or '-'; C[s]+=1
        if s=='wind' or t.get('generator:method')=='wind_turbine': W.append((x,y,t))
    if r['class']=='subway_station' or (t.get('station') in('subway','light_rail','monorail')): M.append((x,y,(r['names'] or {}).get('primary'),t))
print(C.most_common(12)); print(len(W),'wind',len(M),'metro'); print(W[0][2],M[0]); print(collections.Counter(k for w in W for k in w[2]).most_common(20))
pickle.dump((W,M),open(sys.argv[2],'wb'))
