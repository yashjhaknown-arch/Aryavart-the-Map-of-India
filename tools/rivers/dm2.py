# dams of the open map with name, river and district -> rv/od.pkl
import pyarrow.parquet as pq,shapely,numpy as np,pickle,collections,json,re
D=pickle.load(open('rv/dg.pkl','rb'));ID=[i for i,_ in D];TR=shapely.STRtree([g for _,g in D])
t=pq.read_table('rv/ovdam.parquet').to_pylist();o=[]
for q in t:
    if q['class'] not in('dam','weir'):continue
    g=shapely.from_wkb(q['geometry']);m=g.representative_point() if g.geom_type!='LineString' else g.interpolate(.5,normalized=True);j=TR.query(m,predicate='intersects')
    if not len(j):continue
    c=np.concatenate([np.asarray(p.coords) for p in ([g] if g.geom_type=='LineString' else [g.exterior] if g.geom_type=='Polygon' else [m])]);f=np.cos(np.radians(m.y));L=float(np.hypot(np.diff(c[:,0])*f,np.diff(c[:,1])).sum()*111.32) if len(c)>1 else 0
    if g.geom_type=='Polygon':
        b=np.asarray(g.minimum_rotated_rectangle.exterior.coords) if g.minimum_rotated_rectangle.geom_type=='Polygon' else c;e=np.hypot(np.diff(b[:,0])*f,np.diff(b[:,1]))*111.32;L=max(float(e.max()),L/2-.02)
    o.append(dict(c=q['class'],n=(q['names'] or {}).get('primary'),nn=q['names'],t=dict(q['source_tags'] or []),w=q['wikidata'],x=m.x,y=m.y,km=L,gt=g.geom_type,d=ID[j[0]]))
pickle.dump(o,open('rv/od.pkl','wb'));print(len(o),collections.Counter((x['c'],x['gt']) for x in o),'named',sum(bool(x['n']) for x in o))
K=collections.Counter(k for x in o for k in x['t']);print(K.most_common(60))
R=json.load(open('./site/data/rivers.json'));W=[];print(str(R['d'][5])[:500])
