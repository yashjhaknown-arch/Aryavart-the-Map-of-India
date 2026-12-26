# reads the outlines of a packed district file
import numpy as np,shapely
def deco(t):
    sc=np.array(t['transform']['scale']);tr=np.array(t['transform']['translate']);A=[np.cumsum(np.array(q),0)*sc+tr for q in t['arcs']]
    def ring(r):
        o=[A[i] if i>=0 else A[~i][::-1] for i in r];return np.vstack([o[0]]+[x[1:] for x in o[1:]])
    def g_(g):
        if not g.get('type'):return None
        P=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']];o=[]
        for p in P:
            R=[ring(r) for r in p];R=[r for r in R if len(r)>3]
            if R:o.append(shapely.Polygon(R[0],R[1:]))
        return shapely.make_valid(shapely.multipolygons(o)) if o else None
    return [g_(g) for g in t['objects']['v']['geometries']]
