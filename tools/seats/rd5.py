# rd5.py : redrawn states + unchanged states -> out12/fix.geojson
import json,pickle,os,shapely,numpy as np
B='./';F=json.load(open(B+'out12/fix_s1.geojson'))['features'];N={}
for f in sorted(os.listdir(B+'out12/rd')):
    if f.endswith('_g.pkl'):N[f[:2]]=pickle.load(open(B+'out12/rd/'+f,'rb'))
out=[];k=0;pt=[0,0]
for f in F:
    i=f['properties'].get('i');st=i.split('-')[0] if i else None
    if st in N and N[st].get(i) is not None:
        g=N[st][i];ps=[p for p in shapely.get_parts(g) if p.geom_type=='Polygon'];mx=max(p.area for p in ps)
        ps=[p for p in ps if p.area>2e-7 or p.area==mx];g=shapely.multipolygons(ps) if len(ps)>1 else ps[0]
        k+=1;pt[0]+=shapely.get_num_coordinates(g);out.append(dict(type='Feature',properties=f['properties'],geometry=json.loads(shapely.to_geojson(g))))
    else:pt[1]+=shapely.get_num_coordinates(shapely.geometry.shape(f['geometry']));out.append(f)
json.dump(dict(type='FeatureCollection',features=out),open(B+'out12/fix.geojson','w'),separators=(',',':'));print('states',sorted(N),'seats redrawn',k,'of',len(F),'points (each border twice)',pt)
