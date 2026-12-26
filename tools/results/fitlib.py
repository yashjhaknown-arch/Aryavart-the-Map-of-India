# moves an old outline until its border lies on today's border
import numpy as np,shapely
from scipy.spatial import cKDTree
def pts(g,step):
    out=[]
    for l in shapely.get_parts(shapely.boundary(g)):
        for q in shapely.get_parts(l):
            n=int(q.length/step)
            if n>8:out.append(shapely.get_coordinates(shapely.line_interpolate_point(q,np.linspace(0,1,n,endpoint=False),normalized=True)))
    return np.vstack(out)
base=lambda u,v,o:np.c_[np.ones(len(u)),u,v]if o==1 else np.c_[np.ones(len(u)),u,v,u*u,u*v,v*v]
def fit(OG,NG,pairs=()):          # old shapes, new shapes, [(old lon,lat,new lon,lat)] of the same names
    new=shapely.union_all([shapely.buffer(g,.002) for g in NG]);old=shapely.union_all([shapely.buffer(g,.002) for g in OG])
    k=float(np.cos(np.radians(shapely.centroid(new).y)));W=lambda p:np.c_[p[:,0]*k,p[:,1]]*111.2;c0=W(np.array([[shapely.centroid(old).x,shapely.centroid(old).y]]))[0]
    a=W(pts(old,.02));T=cKDTree(W(pts(new,.01)));sc=max(np.ptp(a,0))/2;q=np.array(pairs)if len(pairs)else None
    sh=np.median(W(q[:,:2])-W(q[:,2:]),0) if q is not None else np.zeros(2);M=np.zeros((3,2));M[0]=-sh;o=1;d0=np.median(T.query(a)[0]);uv=lambda p:((p-c0)/sc).T
    for it in range(90):
        if it==45:o=2;M=np.vstack([M,np.zeros((3,2))])
        z=a+base(*uv(a),o)@M;d,i=T.query(z);w=d<=max(np.quantile(d,.8),.4);A=base(*uv(a[w]),o);r=T.data[i[w]]-a[w];wt=1/np.sqrt(.3+d[w]);M=np.linalg.lstsq(A*wt[:,None],r*wt[:,None],rcond=None)[0]
    t=dict(M=M,c0=c0,sc=sc,k=k);d1=np.median(T.query(a+base(*uv(a),2)@M)[0]);s=[len(a),round(float(d0),2),round(float(d1),2)]
    if q is not None:x,y=W(q[:,:2]),W(q[:,2:]);s+=[len(q),round(float(np.median(np.hypot(*(x-y).T))),1),round(float(np.median(np.hypot(*(x+base(*uv(x),2)@M-y).T))),1)]
    return t,s
def warp(g,t):
    def f(p):
        w=np.c_[p[:,0]*t['k'],p[:,1]]*111.2;w=w+base(*((w-t['c0'])/t['sc']).T,2)@t['M'];return np.c_[w[:,0]/t['k'],w[:,1]]/111.2
    return shapely.make_valid(shapely.transform(g,f))
