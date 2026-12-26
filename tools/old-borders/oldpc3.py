# oldpc3.py : Lok Sabha seat of every old assembly seat from three clues: place, the source's own number, and seats numbered in a row -> out12/old/pc3.pkl
import shapefile,shapely,pickle,collections,random,math,numpy as np
from shapely.geometry import shape
from shapely import affinity
from multiprocessing import Pool
B='./';D=B+'dl/skthewimp__india-constituency-maps/pre2008/'
def rd(f,a,b):return [(x.record['ST_CODE'],int(x.record[a]),x.record[b],int(x.record['PC_NO'] or 0),shapely.make_valid(shapely.simplify(shape(x.shape),.004))) for x in shapefile.Reader(f,encoding='latin1').iterShapeRecords()]
A=[a for a in rd(D+'assembly/india_assembly.shp','AC_NO','AC_NAME') if a[0]!='S09']+rd(B+'dl12/jk/S09_AC.shp','AC_NO','AC_NAME');P=rd(D+'parliamentary/india_parliamentary.shp','PC_NO','PC_NAME')
FREE={'S02','S03','S05','S09','S14','S15','S16','S17','S21','S26','S27','S28','U07','U05','S23'}
def job(c):
    rnd=random.Random(5);a=sorted((x for x in A if x[0]==c),key=lambda x:x[1]);p=sorted((x for x in P if x[0]==c),key=lambda x:x[1]);n,m=len(a),len(p);nm={x[1]:x[2] for x in p}
    if m==1:return c,({x[1]:p[0][1] for x in a},nm),'one seat'
    ix={x[1]:j for j,x in enumerate(p)}
    G=np.array([x[4] for x in a],dtype=object);ar=shapely.area(G);cen=np.c_[shapely.get_x(shapely.centroid(G)),shapely.get_y(shapely.centroid(G))]
    def score(sh):
        S=np.zeros((n,m))
        for j,y in enumerate(p):
            g=affinity.translate(y[4],*sh[j]);t=shapely.area(shapely.intersection(G,g))/ar;S[:,j]=np.where(t>0,t,-np.minimum(3,4*shapely.distance(G,g)))
        for i,x in enumerate(a):
            if x[3] in ix:S[i,ix[x[3]]]+=.35
        return S
    sh=np.zeros((m,2));J=None;k,r=divmod(n,m)
    from scipy.optimize import linear_sum_assignment as lsa
    LAM=.45
    for it in range(4):
        S=score(sh)
        if J is None:
            if c in FREE:J=S.argmax(1)
            else:
                W=np.hstack([S]*k+[S-.4*(e+1) for e in range(2 if r else 0)]);i,q=lsa(-W);J=np.zeros(n,int);J[i]=q%m
        def loc(i,v):return S[i,v]+LAM*((i>0 and J[i-1]==v)+(i<n-1 and J[i+1]==v))
        T=.5
        for s in range(260*n):
            T=.5*(1-s/(260*n))+.004;i=rnd.randrange(n)
            if c in FREE:
                v=J[i-1] if i and rnd.random()<.45 else (J[(i+1)%n] if rnd.random()<.5 else rnd.randrange(m))
                if v==J[i]:continue
                d=loc(i,v)-loc(i,J[i])
                if d>0 or rnd.random()<math.exp(d/T):J[i]=v
            else:
                h=i+rnd.choice((-6,-5,-4,-3,-2,-1,1,2,3,4,5,6)) if rnd.random()<.5 else rnd.randrange(n)
                if not 0<=h<n or J[h]==J[i]:continue
                u,v=J[i],J[h];d=-loc(i,u)-loc(h,v);J[i],J[h]=v,u;d+=loc(i,v)+loc(h,u)
                if not(d>0 or rnd.random()<math.exp(d/T)):J[i],J[h]=u,v
        for j,y in enumerate(p):
            w=J==j
            if w.any():
                o=shapely.centroid(shapely.union_all(G[w]));q=y[4].centroid;sh[j]=.8*np.array([o.x-q.x,o.y-q.y])
    R={x[1]:p[j][1] for x,j in zip(a,J)};cnt=collections.Counter(R.values());g=S[np.arange(n),J];b=S.max(1);w=np.where(g<b-.3)[0]
    return c,(R,nm),'runs %d'%(1+sum(J[i]!=J[i+1] for i in range(n-1))),'mean',round(float(np.clip(g,0,1).mean()),3),'seats per LS seat',sorted(collections.Counter(cnt.values()).items()),'against the overlay',len(w),[(a[i][2],p[J[i]][2],p[int(S[i].argmax())][2]) for i in w][:8]
if __name__=='__main__':
    O={}
    with Pool(3) as pool:
        for r in pool.imap_unordered(job,sorted({a[0] for a in A},key=lambda c:-sum(x[0]==c for x in A)),chunksize=1):O[r[0]]=r[1];print(r[0],*r[2:],flush=True)
    pickle.dump(O,open(B+'out12/old/pc3.pkl','wb'))
