# oldpc.py : which old Lok Sabha seat every old assembly seat belonged to -> out12/old/pc.pkl {code: ({ac: pc}, {pc: name})}
import shapefile,shapely,pickle,collections,numpy as np
from shapely.geometry import shape
from shapely import affinity
from scipy.optimize import linear_sum_assignment as lsa
B='./';D=B+'dl/skthewimp__india-constituency-maps/pre2008/'
def rd(f,a,b):return [(x.record['ST_CODE'],int(x.record[a]),x.record[b],int(x.record['PC_NO'] or 0),shapely.make_valid(shapely.simplify(shape(x.shape),.004))) for x in shapefile.Reader(f,encoding='latin1').iterShapeRecords()]
A=[a for a in rd(D+'assembly/india_assembly.shp','AC_NO','AC_NAME') if a[0]!='S09']+rd(B+'dl12/jk/S09_AC.shp','AC_NO','AC_NAME');P=rd(D+'parliamentary/india_parliamentary.shp','PC_NO','PC_NAME')
O={};FREE={'S02','S09','S14','S15','S16','S17','S21','S27','S28','U07','S26','U05'}
def job(c):
    a=[x for x in A if x[0]==c];p=[x for x in P if x[0]==c];n,m=len(a),len(p)
    if c not in('S09','U07'):# lay the two maps over each other
        u=shapely.union_all([x[4] for x in a]).bounds;v=shapely.union_all([x[4] for x in p]).bounds;sx,sy=(u[2]-u[0])/(v[2]-v[0]),(u[3]-u[1])/(v[3]-v[1]);p=[(*x[:4],shapely.transform(x[4],lambda q:np.c_[(q[:,0]-v[0])*sx+u[0],(q[:,1]-v[1])*sy+u[1]])) for x in p]
    G=np.array([x[4] for x in a],dtype=object);ca=np.c_[shapely.get_x(shapely.centroid(G)),shapely.get_y(shapely.centroid(G))];ar=shapely.area(G);sh=np.zeros((m,2));best_=(-1,)
    for it in range(1 if c in FREE else 9):# the older maps are a little out of place in the cities: move each Lok Sabha seat over the seats it is made of
        S=np.zeros((n,m));Q=[affinity.translate(y[4],*d) for y,d in zip(p,sh)]
        for j,y in enumerate(Q):
            t=shapely.area(shapely.intersection(G,y))/ar;S[:,j]=np.where(t>0,t,-.3-np.minimum(40,25*shapely.distance(G,y)))
        if c in FREE or c=='S03':J=S.argmax(1)
        else:
            k=n//m;ex=2 if n%m else 0;W=np.hstack([S]*k+[S-.4*(e+1) for e in range(ex)]);i,q=lsa(-W);J=np.zeros(n,int);J[i]=q%m
        v=float((np.clip(S[np.arange(n),J],0,1)).mean())
        if v>best_[0]:best_=(v,S,J,it)
        for j,y in enumerate(Q):
            k=J==j
            if k.any():
                o=shapely.centroid(shapely.union_all(G[k]));d=np.array([o.x-y.centroid.x,o.y-y.centroid.y]);sh[j]+=.6*d
    v,S,J,it=best_
    R={x[1]:p[j][1] for x,j in zip(a,J)};g=S[np.arange(n),J];cnt=collections.Counter(R.values());best=S.max(1);OUT_=(R,{x[1]:x[2] for x in p});w=np.where(g<best-.15)[0]
    return c,OUT_,c,n,m,'round',it,'mean overlap',round(float(np.clip(g,0,1).mean()),3),'seats per LS seat',sorted(collections.Counter(cnt.values()).items()),'against the overlay',len(w),[(a[i][2],p[J[i]][2],round(float(g[i]),2),p[int(S[i].argmax())][2],round(float(best[i]),2)) for i in w][:9]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(3) as pool:
        for r in pool.imap_unordered(job,sorted({a[0] for a in A},key=lambda c:-sum(x[0]==c for x in A)),chunksize=1):O[r[0]]=r[1];print(r[0],*r[3:],flush=True)
    pickle.dump(O,open(B+'out12/old/pc.pkl','wb'))
