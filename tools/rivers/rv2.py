# which way each river runs: a bigger river or the sea at one end, and the angle at which its side rivers come in
import pickle,numpy as np,shapely,json,sys,re
B='./';sys.path.insert(0,B)
sys.path.insert(0,B+'rv')
from geo import layer
O=pickle.load(open(B+'rv/stems.pkl','rb'))
PP,G=layer('./site/data/local.json','d');ID=[p['i'] for p in PP];NM={p['i']:p['n'] for p in PP};G=np.array(G,object);TR=shapely.STRtree(G)
IN=shapely.union_all(shapely.buffer(G,.004));edge=IN.boundary
def dist(x,y):
    c=shapely.Point(x,y);r=TR.query(c,predicate='intersects')
    if len(r):return ID[r[0]]
    n=TR.query_nearest(c,max_distance=.25);return ID[n[0]] if len(n) else None
kx=np.cos(np.radians(23))
Ls=np.array([shapely.LineString(o['p']*[kx,1]) for o in O],object);T=shapely.STRtree(Ls);km=np.array([o['km'] for o in O])
sea=lambda x,y:shapely.Point(x,y).distance(edge)<.09 and (y<21.9 or (x<72.9 and y<23.9))
out=lambda x,y:shapely.Point(x,y).distance(edge)<.05
for i,o in enumerate(O):
    p=o['p'];o['end']=[];
    for e in(0,-1):
        x,y=p[e];pt=shapely.Point(x*kx,y);c=[j for j in T.query(pt.buffer(.03)) if j!=i and Ls[j].distance(pt)<.02]
        big=[j for j in c if km[j]>o['km']*.75 or (0.03<Ls[j].project(pt,normalized=True)<.97 and km[j]>o['km']*.35)]
        o['end'].append(dict(big=max(big,key=lambda j:km[j]) if big else None,sea=sea(x,y),out=out(x,y),c=len(c)))
# angles of side rivers
V=np.zeros(len(O));nv=np.zeros(len(O),int)
for t,o in enumerate(O):
    if o['km']<15:continue
    for e in(0,-1):
        p=o['p'] if e==-1 else o['p'][::-1];pt=shapely.Point(p[-1][0]*kx,p[-1][1])
        for j in T.query(pt.buffer(.02)):
            if j==t or km[j]<o['km']*.6 or Ls[j].distance(pt)>.012:continue
            L=Ls[j];s=L.project(pt)
            if s<.05 or s>L.length-.05:continue
            a=np.array(L.interpolate(s-.05).coords[0]);b=np.array(L.interpolate(s+.05).coords[0]);q=p*[kx,1];cum=np.r_[0,np.cumsum(np.hypot(*np.diff(q[::-1],axis=0).T))];k=min(np.searchsorted(cum,.06),len(q)-1);v=q[-1]-q[::-1][k]
            u=b-a;c=np.dot(u,v)/(np.hypot(*u)*np.hypot(*v)+1e-9);V[j]+=c*min(1,o['km']/60);nv[j]+=1
amb=[]
for i,o in enumerate(O):
    a,b=o['end'];s=0
    if b['sea'] and not a['sea']:s+=3
    if a['sea'] and not b['sea']:s-=3
    if b['big'] is not None and a['big'] is None:s+=2.2
    if a['big'] is not None and b['big'] is None:s-=2.2
    v=V[i]/max(1,nv[i])*min(2.5,nv[i]**.5) if nv[i] else 0;s+=2*v
    o['sc']=s;o['vote']=(round(float(v),2),int(nv[i]))
    if s<0:o['p']=o['p'][::-1];o['end']=[b,a]
    if abs(s)<1.6 or (abs(v)>.6 and np.sign(v)!=np.sign(s)):amb.append(o)
for o in O:o['d']=[dist(*o['p'][0]),dist(*o['p'][-1])]
pickle.dump(O,open(B+'rv/stems2.pkl','wb'))
def say(o):
    e=o['end'][1];return f"{o['n']} {o['km']:.0f}: {NM.get(o['d'][0])} > {NM.get(o['d'][1])}"+(' SEA' if e['sea'] else ' OUT' if e['out'] else '')+(f" [{O[e['big']]['n']}]" if e['big'] is not None else '')
print('AMB',len(amb));print(' ; '.join(say(o)+f" s{o['sc']:.1f}" for o in sorted(amb,key=lambda o:-o['km'])[:130]))
print('MAIN');print(' ; '.join(say(o) for o in sorted([o for o in O if o not in amb],key=lambda o:-o['km'])[:70]))
