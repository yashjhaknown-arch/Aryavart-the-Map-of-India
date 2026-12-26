# district files: city areas that carried a small neighbour's name join their city; Delhi's city is cut along the districts of its seats
import sys,json,gzip,pickle,os,shutil,collections,numpy as np,shapely,pandas as pd,subprocess
from shapely.geometry import mapping
B='./';sys.argv=['x',B,B+'re13'];sys.path.insert(0,B);import relab
from w10a import polys
K=pickle.load(open(B+'out/key13_s1.pkl','rb'));T=pickle.load(open(B+'out/tag13.pkl','rb'));M=pd.read_pickle(B+'out/w1.pkl')
def rd(s):
    f=f'{B}out/w13_s1/{s}.gz'
    if not os.path.exists(f):shutil.copy(f'{B}out/w13/{s}.gz',f)
    return json.loads(gzip.open(f).read())
def wr(s,t):
    j=json.dumps(t,separators=(',',':'),ensure_ascii=False,allow_nan=False);assert j.isascii();open(f'{B}out/w13/{s}.gz','wb').write(gzip.compress(j.encode(),7,mtime=0))
def stitch(A,L):
    # rings of several geometries -> rings of their union: arcs used both ways fall away
    u=collections.Counter(a for g in L for p in g for r in p for a in r);ar=[a for a in u if not(~a in u)];st=collections.defaultdict(list);pt=lambda a:(tuple(np.cumsum(A[a if a>=0 else ~a],0)[0 if a>=0 else -1]),tuple(np.cumsum(A[a if a>=0 else ~a],0)[-1 if a>=0 else 0]))
    E={a:pt(a) for a in ar}
    for a,(p,q) in E.items():st[p].append(a)
    R=[];left=set(ar)
    while left:
        a=next(iter(left));r=[a];left.discard(a);s,e=E[a]
        while e!=s:
            c=[b for b in st[e] if b in left]
            if not c:break
            b=c[0];r.append(b);left.discard(b);e=E[b][1]
        assert e==s,('open ring',len(r));R.append(r)
    P=[]
    for r in R:
        c=[np.cumsum(A[a],0) if a>=0 else np.cumsum(A[~a],0)[::-1] for a in r];c=np.vstack([c[0]]+[x[1:] for x in c[1:]]);P.append((shapely.Polygon(c),r))
    P=[(p,r) for p,r in P if p.area>0];P.sort(key=lambda x:-x[0].area);out=[]
    for p,r in P:
        for o in out:
            if o[0].buffer(0).contains(p.representative_point()) and not any(h.contains(p.representative_point()) for h in o[2]):o[1].append(r);o[2].append(p.buffer(0));break
        else:out.append([p,[r],[]])
    return [o[1] for o in out]
ch=[]
for (st,c,x,y),new in relab.RL.items():
    if st=='dl':continue
    s=[k for k in K if k[:2]==st and c in K[k][0] and new in K[k][0]];assert len(s)==1,(c,new,s,[k for k in K if k[:2]==st and c in K[k][0]]);s=s[0]
    t=rd(s) if s not in [q for q,_ in ch] else json.loads(gzip.open(f'{B}out/w13/{s}.gz').read());V=t['objects']['v']['geometries'];tv=K[s][0];G=polys(t,V)
    b=[i for i,q in enumerate(tv) if q==c and G[i] is not None];a=[i for i,q in enumerate(tv) if q==new and G[i] is not None]
    pt=shapely.Point(x,y);bi=min(b,key=lambda i:G[i].centroid.distance(pt));ai=max(a,key=lambda i:G[i].area)
    g=lambda i:V[i]['arcs'] if V[i]['type']=='MultiPolygon' else [V[i]['arcs']]
    # the small place can own other polygons that are right: only the piece near the point moves
    pieces=[p for p in g(bi)];mv=[];keep=[]
    from shapely.geometry import Polygon
    for p in pieces:
        q=polys(t,[dict(type='Polygon',arcs=p)])[0];(mv if q.area*11300>12 and q.distance(pt)<.08 else keep).append(p)
    n=stitch(t['arcs'],[g(ai),mv]);was=G[ai].area;V[ai]['type']='MultiPolygon';V[ai]['arcs']=n
    if keep:V[bi]['type']='MultiPolygon';V[bi]['arcs']=keep
    else:V[bi]['type']=None;V[bi].pop('arcs',None)
    N=polys(t,[V[ai]])[0];print(s,V[bi]['properties'],'->',V[ai]['properties'],'km2',round(was*11300,1),'+',round(sum(polys(t,[dict(type='Polygon',arcs=p)])[0].area for p in mv)*11300,1),'=',round(N.area*11300,1),'pieces',len(n),'kept',len(keep),'same code',len(a),len(b));wr(s,t);ch.append((s,new))
# --- Delhi
t=json.load(open(B+'re13/data/seats.json'));A=[g for g in t['objects']['ac']['geometries'] if g['properties']['i'][:3]=='dl-'];SG=polys(t,A);no=[int(g['properties']['i'][3:]) for g in A];of={n:d for d,L in relab.DELHI.items() for n in L}
SD={d:shapely.make_valid(shapely.union_all([SG[k] for k in range(len(no)) if of[no[k]]==d])) for d in relab.DELHI}
D=pickle.load(open(B+'out12/rd/dl_u.pkl','rb'))['u'];tv,_=relab.codes('dl',D.tv.values,D.x.values,D.y.values);D=D.assign(c=tv);un=lambda c:shapely.make_valid(shapely.union_all([shapely.make_valid(g) for g in D.g[D.c==c]]))
city,ndmc,cantt=un('800441'),un('800442'),un('800443');pg=lambda g:shapely.union_all([p for p in shapely.get_parts(shapely.make_valid(g)) if p.geom_type in('Polygon','MultiPolygon')] or [shapely.Polygon()])
left=city;PC={}
for d,g in SD.items():
    p=pg(city.intersection(g));p=shapely.union_all([q for q in shapely.get_parts(p) if q.area*11300>.02] or [shapely.Polygon()]);PC[d]=p;left=left.difference(p)
def between(q,PC): # the river belongs to no seat: each district gets its half
    b=q.buffer(.0015);P=[];lab=[]
    for d,g in PC.items():
        if g.is_empty:continue
        l=shapely.intersection(g.boundary,b);c=shapely.get_coordinates(shapely.segmentize(l,.0007)) if not l.is_empty else np.zeros((0,2));P.append(c);lab+=[d]*len(c)
    if len(set(lab))<2:return {}
    P=np.vstack(P);lab=np.array(lab);_,i=np.unique(np.round(P,7),axis=0,return_index=True);P,lab=P[i],lab[i];V=shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(P),extend_to=q.envelope.buffer(.02)));a,c=shapely.STRtree(V).query(shapely.points(P),predicate='intersects');o={}
    for d in set(lab):o[d]=pg(shapely.intersection(q,shapely.union_all(V[np.unique(c[lab[a]==d])])))
    return o
P0=dict(PC)
for q in list(shapely.get_parts(pg(left))):
    if q.area*11300<.3:continue
    o=between(q,P0)
    if len(o)<2:continue
    left=left.difference(q);print('river',round(q.area*11300,1),{d:round(g.area*11300,1) for d,g in o.items()})
    for d,g in o.items():PC[d]=pg(PC[d].union(g))
for q in shapely.get_parts(pg(left)): # crumbs outside every seat go to the nearest part
    if q.area>0:d=min(PC,key=lambda d:PC[d].distance(q) if not PC[d].is_empty else 9);PC[d]=PC[d].union(q)
print('city km2',round(city.area*11300,1),{d:round(p.area*11300,1) for d,p in PC.items()},'New Delhi council',round(ndmc.area*11300,1),'cantonment',round(cantt.area*11300,1))
F=[];K2=dict(K);src={}
PT=pickle.load(open(B+'out12/pt13.pkl','rb'));mvd=collections.Counter()
for s in sorted(k for k in K if k[:3]=='dl-'):
    t=rd(s);V=t['objects']['v']['geometries'];tv,gc=K[s];src[s]=t;d=t['d']['n'];g_={};rows=M.loc[T[s]]
    for q,g in zip(rows.tv,rows.g):g_.setdefault(q,[]).append(g)
    ntv=[]
    for i,q in enumerate(tv):
        if q in('800441','800442','800443'):continue
        gg=shapely.union_all([shapely.make_valid(x) for x in g_[q]]);L=PT.get(q) if str(q).isdigit() and int(q)>0 and sum(q in K[z][0] for z in K if z[:3]=='dl-')==1 else None
        if L:no_=max(L,key=lambda x:x[1])[0];to=of[int(no_[3:])]
        else:
            r=gg.representative_point();to=min(SD,key=lambda d:SD[d].distance(r))
        to='dl-'+to.lower().replace(' ','-');mvd[s,to]+=s!=to
        F.append(dict(type='Feature',properties=dict(s=to,p={k:v for k,v in V[i]['properties'].items() if k!='g'},q=q),geometry=mapping(gg)))
    if not PC[d].is_empty:F.append(dict(type='Feature',properties=dict(s=s,p=dict(n='Dmc',t=1),q='800441'),geometry=mapping(PC[d])))
    if d=='New Delhi':F+=[dict(type='Feature',properties=dict(s=s,p=dict(n=n,t=1),q=q),geometry=mapping(g)) for q,n,g in(('800442','Ndmc',ndmc),('800443','Delhi Cantonment',cantt))]
print('villages moved',{k:v for k,v in mvd.items() if v});F.sort(key=lambda f:f['properties']['s'])
for i,f in enumerate(F):f['properties']=dict(_=i,s=f['properties']['s'],p=json.dumps(f['properties']['p']),q=f['properties']['q'])
json.dump(dict(type='FeatureCollection',features=F),open(B+'out/dl_v.geojson','w'))
r=subprocess.run([B+'node/node_modules/.bin/mapshaper','-i',B+'out/dl_v.geojson','name=v','snap','-clean','overlap-rule=min-area','sliver-control=0','gap-fill-area=0.05km2','allow-empty','-simplify','weighted','keep-shapes','30%','-split','s','-o',B+'out/dlv/','format=topojson','quantization=16000','singles'],capture_output=True,text=True);print(r.stderr[-300:])

for s,t0 in src.items():
    t=json.load(open(f'{B}out/dlv/{s}.json'));k=list(t['objects'])[0];V=t['objects'][k]['geometries'];V.sort(key=lambda g:g['properties']['_']);want=[f['properties'] for f in F if f['properties']['s']==s];assert [g['properties']['_'] for g in V]==[w['_'] for w in want],s
    tv=[g['properties']['q'] for g in V]
    for g in V:g['properties']=json.loads(g['properties']['p'])
    d=t0['d'];nw=[w for w in d['w'] if w['n'].startswith('Delhi')]+([w for w in src['dl-new-delhi']['d']['w'] if w['n'].startswith('New Delhi')] if s=='dl-new-delhi' else []);d['w']=nw or [w for w in src['dl-shahdara']['d']['w'] if w['n'].startswith('Delhi')]
    nw=d['w']
    d['g']=[];d['b']=[]
    n=dict(type='Topology',arcs=t['arcs'],transform=t['transform'],objects=dict(v=dict(type='GeometryCollection',geometries=V)),d=d);assert set(t0)==set(n),(set(t0),set(n));wr(s,n);K2[s]=(tv,[]);print(s,len(V),'without shape',sum(1 for g in V if not g.get('type')),'arcs',len(t['arcs']),'wards',[w['n'] for w in nw],os.path.getsize(f'{B}out/w13/{s}.gz'),os.path.getsize(f'{B}out/w13_s1/{s}.gz'))
pickle.dump(K2,open(B+'out/key13.pkl','wb'));print(sorted({s for s,_ in ch}))

# ward maps point to the place of their town in the new list
for s_ in sorted(K):
    if s_[:3]!='dl-':continue
    f=f'{B}out/w13/{s_}.gz';t=json.loads(gzip.open(f).read())
    for x in t['d']['w']:x['t']=K2[s_][0].index('800442' if x['n'].startswith('New Delhi') else '800441')
    open(f,'wb').write(gzip.compress(json.dumps(t,separators=(',',':'),ensure_ascii=False).encode(),9))
