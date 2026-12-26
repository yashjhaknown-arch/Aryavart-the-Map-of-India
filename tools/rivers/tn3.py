# is there a hill above each mapped tunnel? heights: AWS Terrain Tiles (SRTM and others), zoom 12
import pickle,shapely,numpy as np,collections,os,sys,time,urllib.request,io,re
from concurrent.futures import ThreadPoolExecutor
from shapely.ops import linemerge
from PIL import Image
T0=time.time();T=pickle.load(open('rv/tj.pkl','rb'));Z=12;N=2**Z
def metro(x):
    s=' '.join(x['n']+x['r']);return x['c'] in('subway','tram','light_rail','funicular') or bool(re.search(r'metro|\bline[- ]?\d|purple line|pink line|blue line|green line|orange line|yellow line|red line|corridor|RRTS|u/c\)|monorail',s,re.I))
def path(x):
    g=linemerge(x['g']) if len(x['g'].geoms)>1 else x['g'].geoms[0]
    if g.geom_type!='LineString':g=max(g.geoms,key=lambda q:q.length)
    return g
def km(g):
    c=np.asarray(g.coords);f=np.cos(np.radians(c[:,1].mean()));return float(np.hypot(np.diff(c[:,0])*f,np.diff(c[:,1])).sum()*111.32)
C=[]
for x in T:
    if metro(x):continue
    g=path(x);L=km(g)
    if L<.2:continue
    n=max(9,int(L/.04)+1);p=np.array([g.interpolate(i/(n-1),normalized=True).coords[0] for i in range(n)]);C.append((x,g,L,p))
def px(p):
    X=(p[:,0]+180)/360*N;s=np.radians(p[:,1]);Y=(1-np.log(np.tan(s)+1/np.cos(s))/np.pi)/2*N;return X,Y
def ij(p):
    X,Y=px(p);x=X*256-.5;y=Y*256-.5;return x,y,np.floor(x).astype(int),np.floor(y).astype(int)
need=set()
for _,_,_,p in C:
    x,y,i,j=ij(p)
    for a in(0,1):
        for b in(0,1):need|=set(zip(((i+a)//256).tolist(),((j+b)//256).tolist()))
print('candidates',len(C),'tiles',len(need))
def get(t):
    f=f'rv/dem/{t[0]}_{t[1]}.png'
    if not os.path.exists(f):
        for k in range(4):
            try:
                b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{t[0]}/{t[1]}.png',timeout=20).read();open(f,'wb').write(b);break
            except Exception as e:
                if k==3:print('ERR',t,e);return t,None
                time.sleep(1+k)
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32);return t,a[...,0]*256+a[...,1]+a[...,2]/256-32768
with ThreadPoolExecutor(16) as p:H=dict(p.map(get,sorted(need)))
print('tiles read',len(H),round(time.time()-T0))
def ht(p):
    x,y,i,j=ij(p);u=x-i;v=y-j
    def q(a,b):return np.array([H[(m//256,n//256)][n%256,m%256] for m,n in zip(a,b)])
    return q(i,j)*(1-u)*(1-v)+q(i+1,j)*u*(1-v)+q(i,j+1)*(1-u)*v+q(i+1,j+1)*u*v
O=[]
for x,g,L,p in C:
    h=ht(p);t=np.linspace(0,1,len(h));c=h-(h[0]*(1-t)+h[-1]*t);O.append(dict(s=x['s'],c=x['c'],n=x['n'],r=x['r'],w=x['w'],d=x['d'],km=L,g=g,h=h,cov=float(c.max()),sh=float((c>8).mean()),k=x['k'],m=tuple(p[len(p)//2])))
pickle.dump(O,open('rv/th.pkl','wb'));print(round(time.time()-T0))
for s in('road','rail'):
    A=[o for o in O if o['s']==s];print(s,len(A),'cover>=15:',sum(o['cov']>=15 for o in A),'>=8:',sum(o['cov']>=8 for o in A),'flat:',sum(o['cov']<8 for o in A))
for o in sorted([o for o in O if o['cov']<12],key=lambda o:-o['km'])[:50]:print(round(o['km'],2),round(o['cov']),round(o['sh'],2),o['s'],o['c'],o['n'][:2],o['r'][:2],o['d'],[v for v in o['w'] if v!='is_tunnel'],[round(v,3) for v in o['m']])
