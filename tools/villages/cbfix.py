# Cooch Behar's village file: the unsurveyed enclaves that lie in Bangladesh since 2015 go, those inside India stay
import sys;sys.path.insert(0,'./');sys.argv=['x','.','./re13']
from vf import *
import shapely,os,shutil,w10a,pkarc
l=pkarc.load(S+'data/local.json');G0=l['objects']['d']['geometries'];D=shapely.make_valid(next(p for g,p in zip(G0,w10a.polys(l,G0)) if g['properties']['i']=='d-wb-cooch-behar'))
if not os.path.exists(B+'out12/d47_old.json'):shutil.copy(S+'d/47.json',B+'out12/d47_old.json')
K=json.load(open(B+'out12/d47_old.json'));J,A,bits=rd(K[5]);al,ax,ay,px,py,G,R=A[:7];sc=np.array(J['sc']);tr=np.array(J['tr'])
arcs=[];k=x=y=0
for i,n in enumerate(al):
    x+=ax[i];y+=ay[i];a=[[x,y]]+[[px[k+j],py[k+j]] for j in range(n-1)];k+=n-1;arcs.append(np.cumsum(np.array(a,float),0)*sc+tr)
ref=np.cumsum(R);g=r=0;F=[]
for i in range(len(J['N'])):
    c=G[g];g+=1;P=[]
    for _ in range(c):
        m=G[g];g+=1;Q=[]
        for _ in range(m):
            q=G[g];g+=1;Q.append(ref[r:r+q].tolist());r+=q
        P.append(Q)
    F.append(P)
assert g==len(G) and r==len(R)
ring=lambda q:np.vstack([arcs[a] if a>=0 else arcs[~a][::-1] for a in q])
i=J['N'].index('Nan');keep=[]
for p in F[i]:
    s=shapely.make_valid(shapely.Polygon(ring(p[0])));f=s.intersection(D).area/s.area;print(round(s.area*11100,2),'km2',round(s.centroid.y,4),round(s.centroid.x,4),'inside India',round(f,2))
    if f>.3:keep.append(p)
print(len(F[i]),'->',len(keep));F[i]=keep;g2=[];r2=[]
for P in F:
    g2.append(len(P))
    for Q in P:
        g2.append(len(Q))
        for q in Q:g2.append(len(q));r2+=q
A[5]=np.array(g2,np.int64);A[6]=np.diff(np.array([0]+r2,np.int64));K[5]=wr(J,A,bits);J2,A2,b2=rd(K[5]);assert b2==bits and all((a==b).all() for a,b in zip(A,A2));open(S+'d/47.json','w').write(json.dumps(K,separators=(',',':')));print(os.path.getsize(B+'out12/d47_old.json'),os.path.getsize(S+'d/47.json'))
