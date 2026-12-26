# Lakshadweep: islands too small to see keep a little mark
import sys,json,gzip
S='./';sys.path.insert(0,S);sys.argv=['x',S,S+'re13'];import w10a
from shapely.ops import unary_union
from shapely.geometry import Polygon
F='./site/data/local.json';L=json.load(open(F));sx,sy=L['transform']['scale'];tx,ty=L['transform']['translate'];print('scale',sx,sy,'arcs',len(L['arcs']))
T=json.loads(gzip.open(S+'out/w13/ld-lakshadweep.gz').read());P=w10a.polys(T,T['objects']['v']['geometries']);U=unary_union([p.buffer(.0004) for p in P if not p.is_empty]).buffer(-.0004)
g=[x for x in L['objects']['d']['geometries'] if x['properties']['i']=='d-ld-lakshadweep'][0];out=[]
for q in U.geoms:
    for tol in(.0009,.0006,.0003,0):
        r=q.simplify(tol).exterior.coords;z=[(round((x-tx)/sx),round((y-ty)/sy)) for x,y in r];a=[z[0]]
        for p in z[1:]:
            if p!=a[-1]:a.append(p)
        if len(set(a))>=4 and Polygon(a).area>0:break
    else:
        # very small: a little square in its place, so that the island still has a mark
        x,y=[round(v) for v in((q.centroid.x-tx)/sx,(q.centroid.y-ty)/sy)];a=[(x-1,y-1),(x-1,y+1),(x+1,y+1),(x+1,y-1),(x-1,y-1)]
    if a[0]!=a[-1]:a.append(a[0])
    d=[a[0]]+[(b[0]-c[0],b[1]-c[1]) for c,b in zip(a,a[1:])];L['arcs'].append([list(p) for p in d]);out.append([[len(L['arcs'])-1]])
g['type']='MultiPolygon';g['arcs']=out;print('islands',len(out),[len(L['arcs'][o[0][0]]) for o in out])
json.dump(L,open(F,'w'),ensure_ascii=False,separators=(',',':'))
G=[g];p=w10a.polys(L,G)[0];print(p.is_valid,[round(v,2) for v in p.bounds])
