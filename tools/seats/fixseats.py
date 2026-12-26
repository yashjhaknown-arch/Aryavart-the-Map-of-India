# clear mistakes of the open boundary file put right -> out12/fix.geojson (ac + areas without assembly) ; list of touched seats -> out12/fix.pkl
import pickle,pandas as pd,json,numpy as np,shapely,sys,re,collections
from shapely import affinity
from shapely.geometry import mapping
from shapely.ops import nearest_points
B='./';sys.argv=['x',B,B+'re12'];sys.path.insert(0,B)
from w10a import polys
t=json.load(open(B+'re12/data/seats.json'));GA=t['objects']['ac']['geometries'];G={g['properties']['i']:p for g,p in zip(GA,polys(t,GA))};N={g['properties']['i']:g['properties']['n'] for g in GA}
ids=[i for i in G if G[i] is not None];W=pd.read_pickle(B+'out12/w1t.pkl');V={}
def vill(st):
    if st not in V:
        q=ALL[ALL.st==st];V[st]=q
    return V[st]
one=lambda g:shapely.union_all([p for p in shapely.get_parts(shapely.get_parts(shapely.make_valid(g))) if p.geom_type=='Polygon'])
touched=collections.defaultdict(list)
def give(x,y,r,why):# piece r of seat x becomes part of seat y
    X,Y=G[x],G[y];r=one(r.intersection(X))
    # only what hangs together with the seat comes over; far crumbs of a town stay where they are
    q=one(shapely.union_all([Y,r.buffer(2e-5)]));q=max(shapely.get_parts(q),key=lambda p:p.area);r=one(shapely.union_all([p for p in shapely.get_parts(r) if p.representative_point().intersects(q)]))
    if r.is_empty or r.area<3e-5:return
    if r.intersection(Y.buffer(3e-5)).area<.004*3e-5:# they meet in a corner only: a short bridge
        a,b=nearest_points(r,Y);r=one(shapely.union_all([r,b.buffer(.0065).intersection(X)]));print('   bridge',N[y])
    X2=one(X.difference(r));o=one(X2.buffer(-.0012).buffer(.0013).intersection(X2));sl=[p for p in shapely.get_parts(X2.difference(o)) if p.geom_type=='Polygon' and p.distance(Y.union(r))<1e-4];X2=one(X2.difference(shapely.union_all(sl))) if sl else X2;Y2=one(shapely.union_all([Y,r,*sl]));Y2=Y2 if len(shapely.get_parts(Y2))<=len(shapely.get_parts(Y)) else one(shapely.union_all([shapely.set_precision(q,1e-6) for q in (Y,r,*sl)],grid_size=1e-6))
    Q=sorted(shapely.get_parts(Y2),key=lambda p:-p.area)
    for p in Q[1:]:
        if p.area>3e-5 and p.intersection(Y).area<.5*p.area:
            a,b=nearest_points(p,Q[0]);d=b.buffer(.0065).intersection(X);Y2=one(shapely.union_all([Y2,d]));X2=one(X2.difference(d));print('   bridge',N[y],round(p.area*11800,1))
    P=sorted(shapely.get_parts(X2),key=lambda p:-p.area);n0=len(shapely.get_parts(X));mv=[p for p in P[1:] if p.area<.15*P[0].area and p.distance(Y2)<1e-4]
    if mv:Y2=one(shapely.union_all([Y2,*mv]));X2=one(shapely.union_all([p for p in P if p not in mv]))
    # crumbs of y that hang on by a corner only, and pinholes, are closed
    Y2=shapely.union_all([shapely.Polygon(p.exterior,[h for h in p.interiors if shapely.Polygon(h).area>2e-5]) for p in shapely.get_parts(Y2)]);P=sorted(shapely.get_parts(Y2),key=lambda p:-p.area);bk=[p for p in P[1:] if (p.area<3e-5 or p.area<4e-4 and p.intersection(Y).area<.5*p.area) and p.distance(X2)<1e-4]
    if bk:Y2=shapely.union_all([p for p in P if p not in bk]);X2=one(shapely.union_all([X2,*bk]))
    X2=one(X2.difference(Y2));km=111.3**2*np.cos(np.radians(Y.centroid.y));print(f"{why}: {round((Y2.area-Y.area)*km,1)} km2 from {x} {N[x]} ({round(X.area*km)}) to {y} {N[y]} ({round(Y.area*km)}) parts {[float(round(p.area*km,1)) for p in sorted(shapely.get_parts(X2),key=lambda p:-p.area)]} / {[float(round(p.area*km,2)) for p in sorted(shapely.get_parts(Y2),key=lambda p:-p.area)]}");G[x],G[y]=X2,Y2;touched[y].append(x);touched[x].append(y)
ALL=pd.read_pickle(B+'out12/wneed.pkl')
def town(tv,y,why,strip=True):
    st=y[:2];q=ALL[(ALL.tv==tv)&(ALL.st==st)];r=one(shapely.union_all([shapely.make_valid(g) for g in q.g if shapely.make_valid(g).distance(G[y])<.25])).buffer(.0012).buffer(-.0012)
    if r.distance(G[y])>1e-4:# villages between the town and its seat come along
        a,b=nearest_points(r,G[y]);l=shapely.LineString([a,b]);v=vill(st);v=v[(abs(v.x-a.x)<.2)&(abs(v.y-a.y)<.2)];s=[shapely.make_valid(g) for g in v.g];s=[g for g in s if g.intersection(l.buffer(.004)).area>.1*min(g.area,l.buffer(.004).area)];r=one(shapely.union_all([r,l.buffer(.004),*s])).buffer(.003).buffer(-.003)
    T=[i for i in ids if i[:2]==st and i!=y and G[i].intersects(r)]
    for x in T:
        if G[x].intersection(r).area>.03*r.area:give(x,y,r,why)
def blocks(x,y,names,why):
    v=vill(x[:2]);v=v[(v.x>G[x].bounds[0]-.05)&(v.x<G[x].bounds[2]+.05)&(v.y>G[x].bounds[1]-.05)&(v.y<G[x].bounds[3]+.05)];tn=set(n for n in names if n.startswith('T:'));isin=lambda r:(r.sdtname in names) if isinstance(r.sdtname,str) else ('T:'+str(r.tv_name) in names or str(r.tv) in names)
    a=[];b=[]
    for r in v.itertuples():(a if isin(r) else b).append(shapely.make_valid(r.g))
    a=one(shapely.union_all(a).intersection(G[x]));b=one(shapely.union_all(b).intersection(G[x]).difference(a));rest=one(G[x].difference(a).difference(b));pt=[];own=[]
    for k,g in enumerate((a,b)):
        c=np.unique(np.round(shapely.get_coordinates(shapely.segmentize(shapely.simplify(g,.004),.02)),4),axis=0);pt.append(c);own+=[k]*len(c)
    pt=np.vstack(pt);_,u=np.unique(pt,axis=0,return_index=True);pt=pt[u];own=np.array(own)[u];C=shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(pt),extend_to=G[x].envelope));i,j=shapely.STRtree(C).query(shapely.points(pt),predicate='intersects');cell=shapely.union_all([C[q] for p,q in zip(i,j) if own[p]==0]);r=one(shapely.union_all([a,rest.intersection(cell)]));r=r.buffer(.004).buffer(-.008).buffer(.004);r=shapely.simplify(one(r),.0015);r=one(r.union(a.buffer(-.003)));P=sorted(shapely.get_parts(r),key=lambda p:-p.area);r=one(shapely.union_all([p for p in P if p.area>.12*P[0].area]));give(x,y,r,why)
def shift(c,dx,dy,why):# city seats that stand beside their city
    old=shapely.union_all([G[i] for i in c]);nb=[i for i in ids if i not in c and i[:2]==c[0][:2] and G[i].distance(old)<.12];new={i:affinity.translate(G[i],dx,dy) for i in c};land=shapely.union_all([old]+[G[i] for i in nb]);new={i:one(g.intersection(land)) for i,g in new.items()};u=shapely.union_all(list(new.values()));km=111.3**2*np.cos(np.radians(old.centroid.y));left=one(old.difference(u));part=collections.defaultdict(list);late=[]
    for p in shapely.get_parts(left):
        L=[(p.boundary.intersection(G[i].buffer(1e-6)).length,i) for i in nb if G[i].distance(p)<1e-5];part[max(L)[1]].append(p)
    for i in nb:
        if G[i].intersects(u) or part.get(i):
            g=one(shapely.union_all([G[i],*part.get(i,[])]).difference(u));P=sorted(shapely.get_parts(g),key=lambda p:-p.area)
            for p in P[1:]:
                L=[(p.boundary.intersection(G[k].buffer(1e-6)).length,k) for k in nb if k!=i and p.area<.12*P[0].area and G[k].distance(p)<1e-5]
                if L and max(L)[0]>.15*p.length:late.append((p,i,max(L)[1]))
            print('  ',why,i,N[i],round(G[i].area*km),'->',round(g.area*km),'km2 parts',len(P),[round(p.area*km,1) for p in P[1:6]]);G[i]=g;touched[i].append(c[0])
    for i in c:G[i]=new[i];touched[i].append('shift')
    for p,i,k in late:print('    piece',round(p.area*km,1),'km2 from',N[i],'to',N[k]);G[i]=one(G[i].difference(p));G[k]=one(shapely.union_all([G[k],p]));touched[k].append(i)
if __name__=='__main__':
    blocks('br-22','br-30',{'Tariani Chowk'},'block')
    blocks('mp-94','mp-95',{'Majholi','T:Majholi'},'block');blocks('mp-94','mp-102',{'Sihora','T:Sihora'},'block')
    blocks('jh-76','jh-77',{'Bishrampur','Pandu','Nawa Bazar','Untari Road','T:Bishrampur'},'block');blocks('jh-56','jh-55',{'Sonua','Goilkera','Gudri'},'block')
    for c,dx,dy,w in((['pb-115'],-2.9,5.0,'Patiala'),(['mh-136','mh-137'],0,-5.0,'Bhiwandi'),(['up-84'],-2.0,.6,'Mathura'),(['mp-41'],-1.0,-2.8,'Sagar'),(['rj-153'],-1.5,-2.8,'Udaipur'),(['mh-141'],-1.6,-1.7,'Ulhasnagar')):
        la=G[c[0]].centroid.y;shift(c,dx/111/np.cos(np.radians(la)),dy/111,w)
    T=[(r[3],r[4],r[1]) for r in pickle.load(open(B+'out12/cases.pkl','rb')) if r[4] not in('uk-25','as-36','nl-46','nl-35','mn-23','as-10','mp-102','jh-77')]
    T+=[('801212' if 0 else tv,y,n) for n,y,tv in MORE] if (MORE:=pickle.load(open(B+'out12/more.pkl','rb'))) else []
    print(len(T),'towns')
    for tv,y,n in T:town(tv,y,n)
    G={i:(None if g is None else one(shapely.set_precision(g,1e-6,mode='pointwise'))) for i,g in G.items()}
    F=[dict(type='Feature',properties=dict(i=g['properties']['i'],c=g['properties']['c']),geometry=mapping(G[g['properties']['i']])) for g in GA if G[g['properties']['i']] is not None]
    gp=t['objects']['pc']['geometries'];have={g['properties']['i'].split('-')[0] for g in GA}
    F+=[dict(type='Feature',properties=dict(k=g['properties']['i']),geometry=mapping(one(shapely.set_precision(p,1e-6,mode='pointwise')))) for g,p in zip(gp,polys(t,gp)) if g['properties']['i'].split('-')[0] not in have]
    json.dump(dict(type='FeatureCollection',features=F),open(B+'out12/fix.geojson','w'));pickle.dump(dict(touched),open(B+'out12/fix.pkl','wb'));print(len(F),'shapes; touched',len(touched),'no shape',[g['properties']['i'] for g in GA if G[g['properties']['i']] is None])
