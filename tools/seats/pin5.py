# area of every PIN code (DataMeet shapes) -> shares of the assembly seats in it. Run in parts: pin5.py <part> <parts>
import struct,sys,pickle,numpy as np
from shapely.geometry import Polygon,MultiPolygon
from shapely import STRtree,make_valid,prepare,points,contains
from shapely.ops import unary_union
k,K=int(sys.argv[1]),int(sys.argv[2]);d='dl12/pcs/india_pincodes'
b=open(d+'.dbf','rb').read();n,hl,rl=struct.unpack('<IHH',b[4:12]);F=[];p=32
while b[p]!=13:
    F.append((b[p:p+11].split(b'\0')[0].decode(),b[p+16]));p+=32
rows=[]
for i in range(n):
    r=b[hl+i*rl:hl+(i+1)*rl];q=1;o={}
    for nm,l in F:o[nm]=r[q:q+l].decode('utf8','replace').strip();q+=l
    rows.append(o)
if k==0:print(F,n,rows[:2])
sx=np.frombuffer(open(d+'.shx','rb').read()[100:],'>i4').reshape(-1,2)[:,0].astype(np.int64)*2
s=open(d+'.shp','rb').read()
def geom(i):
    o=sx[i]+8;t=struct.unpack('<i',s[o:o+4])[0]
    if t==0:return None
    np_,nt=struct.unpack('<2i',s[o+36:o+44]);pa=np.frombuffer(s,'<i4',np_,o+44);P=np.frombuffer(s,'<f8',nt*2,o+44+4*np_).reshape(-1,2);R=[P[a:e] for a,e in zip(pa,list(pa[1:])+[nt])]
    out=[];hole=[]
    for r in R:
        if len(r)<4:continue
        x,y=r.T;A=((x[:-1]*y[1:]-x[1:]*y[:-1]).sum())/2;(out if A<0 else hole).append(r)
    if not out:out,hole=hole,[]
    G=[make_valid(Polygon(r)) for r in out];g=unary_union(G) if len(G)>1 else G[0]
    for h in hole:g=g.difference(make_valid(Polygon(h)))
    return g
G,pr=pickle.load(open('out12/acgeo.pkl','rb'));T=STRtree(G);O={}
for i in range(k,n,K):
    g=geom(i)
    if g is None or g.is_empty:continue
    a=sorted(((G[j].intersection(g).area/g.area,int(j)) for j in T.query(g,predicate='intersects')),reverse=True);q=g.representative_point();c=g.centroid
    if g.contains(c):q=c
    O[i]=(rows[i],[(round(v,3),j) for v,j in a if v>.004],(q.x,q.y),g.area,g.bounds)
pickle.dump(O,open(f'out12/pin5_{k}.pkl','wb'));print(k,len(O))
