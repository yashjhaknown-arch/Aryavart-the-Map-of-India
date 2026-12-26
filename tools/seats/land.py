# neighbouring land in the map's own units, coasts only, kept clear of India's own coast
import json,math,sys
from shapely.geometry import Polygon,MultiPolygon,box,shape
from shapely.ops import unary_union
from shapely.validation import make_valid
def topo(p):
    t=json.load(open(p));tr=t.get('transform');A=[]
    for a in t['arcs']:
        x=y=0;o=[]
        for q in a:
            if tr:x+=q[0];y+=q[1];o.append((x*tr['scale'][0]+tr['translate'][0],y*tr['scale'][1]+tr['translate'][1]))
            else:o.append((q[0],q[1]))
        A.append(o)
    def ring(r):
        o=[]
        for i in r:
            a=A[i] if i>=0 else A[~i][::-1];o+=a[1:] if o else a
        return o
    def geo(g):
        if g['type']=='GeometryCollection':return [p for x in g['geometries'] for p in geo(x)]
        P=[g['arcs']] if g['type']=='Polygon' else g.get('arcs',[])
        return [make_valid(Polygon(ring(p[0]),[ring(h) for h in p[1:] if len(ring(h))>3])) for p in P if len(ring(p[0]))>3]
    o=[]
    for k in t['objects']:o+=geo(t['objects'][k])
    return o
R=math.pi/180;my=lambda y:math.log(math.tan(math.pi/4+y*R/2));x0,x1=68,97.6;sc=1000/((x1-x0)*R);y0=my(37.3)
W=box(48,-6,114,47)
land=unary_union([p.intersection(W) for p in topo(sys.argv[1])])
india=unary_union([p.buffer(0) for p in topo(sys.argv[2])])
print('india bounds',[round(v,2) for v in india.bounds])
# the sea side of India: drop other land that peeps out beyond India's own coast there
sea=Polygon([(60,23.55),(68.05,23.62),(70.5,23.4),(74,21),(77,12),(79.5,13),(80,17),(86,22.4),(88.95,21.95),(89.02,21.5),(92,16),(95.5,14.5),(95.5,5),(60,5)])
land=land.difference(india.buffer(.32).intersection(sea))
land=unary_union([land,india.buffer(-.02)]).buffer(.012).buffer(-.012)   # closes hairline gaps under India
land=land.difference(india.buffer(-.12))                                    # hidden part is not needed
land=land.simplify(.022)
out=[]
for g in (land.geoms if hasattr(land,'geoms') else [land]):
    if g.geom_type!='Polygon' or g.area<.004:continue
    out.append([[(round((x-x0)*R*sc,1),round((y0-my(y))*sc,1)) for x,y in r.coords] for r in [g.exterior,*[h for h in g.interiors if Polygon(h).area>.01]]])
enc=[]
for g in out:
    G=[]
    for r in g:
        px=py=0;q=[]
        for x,y in r[:-1]:
            X,Y=round(x*2),round(y*2);
            if q and X==px and Y==py:continue
            q+=[X-px,Y-py];px,py=X,Y
        G.append(q)
    enc.append(G)
s=json.dumps(enc,separators=(',',':'));open(sys.argv[3],'w').write(s);print(len(out),'pieces',sum(len(r) for g in out for r in g),'points',len(s),'bytes')
