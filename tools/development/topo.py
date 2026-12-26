# reads a TopoJSON file: properties and outline of every shape
import json
from shapely.geometry import Polygon,MultiPolygon
def feats(p):
    t=json.load(open(p));tr=t.get('transform');A=[]
    for a in t['arcs']:
        x=y=0;o=[]
        for q in a:
            if tr:x+=q[0];y+=q[1];o.append((x*tr['scale'][0]+tr['translate'][0],y*tr['scale'][1]+tr['translate'][1]))
            else:o.append(tuple(q))
        A.append(o)
    def ring(r):
        o=[]
        for i in r:
            s=A[i] if i>=0 else A[~i][::-1];o+=s[1:] if o else s
        return o
    for k in t['objects'].values():
        for g in k['geometries']:
            if not g.get('properties') or 'Polygon' not in g['type']:continue
            R=[g['arcs']] if g['type']=='Polygon' else g['arcs']
            ps=[Polygon(ring(x[0]),[ring(h) for h in x[1:] if len(ring(h))>3]).buffer(0) for x in R if len(ring(x[0]))>3]
            yield g['properties'],MultiPolygon([q for z in ps for q in (z.geoms if z.geom_type=='MultiPolygon' else [z]) if not q.is_empty])
