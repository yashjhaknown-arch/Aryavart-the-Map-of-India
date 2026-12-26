# outlines of the states and districts, and distances
import json,numpy as np,shapely,sys
from shapely.geometry import Polygon,MultiPolygon
sys.path.insert(0,".")
import pkarc
def polys(t,geoms):
    s=np.array(t['transform']['scale']);o=np.array(t['transform']['translate']);A={}
    def arc(i):
        j=~i if i<0 else i
        if j not in A:A[j]=np.cumsum(np.array(t['arcs'][j]),0)*s+o
        return A[j][::-1] if i<0 else A[j]
    ring=lambda r:np.vstack([arc(i)[(1 if q else 0):] for q,i in enumerate(r)])
    out=[]
    for g in geoms:
        P=[] if not g.get('type') else [g['arcs']] if g['type']=='Polygon' else g['arcs'];Q=[]
        for p in P:
            R=[ring(r) for r in p]
            if len(R[0])>=4:Q.append(Polygon(R[0],[r for r in R[1:] if len(r)>=4]))
        out.append(shapely.make_valid(MultiPolygon(Q)) if Q else None)
    return out
def layer(f,k):
    t=pkarc.load(f);g=t['objects'][k]['geometries'];return [x['properties'] for x in g],polys(t,g)
