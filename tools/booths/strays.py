# booths whose place lies outside their state (more than 4 km)
import json,glob,re,numpy as np,sys,math
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
from shapely import contains_xy
B='work/booth/';R='./'
sys.path.insert(0,R+'tools/seats');import pkarc
t=pkarc.load(R+'data/seats.json');tr=t['transform'];r=math.pi/180;sc=1000/((97.6-68)*r);my=lambda y:np.log(np.tan(np.pi/4+y*r/2))
A=[]
for a in t['arcs']:
    a=np.cumsum(np.array(a,float),0)*tr['scale']+tr['translate'];A.append(np.column_stack([(a[:,0]-68)*r*sc,(my(37.3)-my(a[:,1]))*sc]))
rg=lambda q:np.vstack([(A[i] if i>=0 else A[~i][::-1])[(n>0):] for n,i in enumerate(q)])
S={}
for g in t['objects']['st']['geometries']:
    P=[Polygon(rg(q[0]),[rg(h) for h in q[1:]]).buffer(0) for q in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])];p=g['properties'];S[p['zz']]=unary_union(P)
print(len(S),list(S)[:5])
km=1/3.0 # about 3 km to one map unit
for f in sorted(glob.glob(B+'raw/_px*_*.npz')):
    yy,st=re.search(r'_px(v?\d+)_(\w\w)',f).groups();z=np.load(f);x,y=z['x'],z['y'];ok=np.isfinite(x)
    k=[s for s in S if s==st or (st=='jk' and s=='la') or (st in('ap','ts') and yy.lstrip('v') in('09','14') and s in('ap','ts'))]
    if not k:continue
    G=unary_union([S[s] for s in k]).buffer(4*km);o=ok&~contains_xy(G,x,y)
    if o.sum()>0:print(yy,st,'outside',int(o.sum()),'of',int(ok.sum()))
