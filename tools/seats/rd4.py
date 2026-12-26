# rd4.py : label grid -> outlines that share their borders -> out12/rd/<st>_g.pkl {seat: polygon}
import pickle,time,numpy as np,shapely,sys,os,collections
import scipy.ndimage as nd
from spl import ctrl
TF,TMIN,TMAX=.0052,.035,.18 # tolerance in km: share of the smaller seat's width, least, most
from shapely.ops import polygonize
B='./'
def smooth(c,it):
    # corners of the grid -> middles of its edges -> running mean; the two ends stay
    if len(c)<4:return c
    ring=np.allclose(c[0],c[-1]);
    if ring:
        p=(c[:-1]+c[1:])/2
        if len(p)<6:return c
        for _ in range(it):p=(np.roll(p,1,0)+2*p+np.roll(p,-1,0))/4
        return np.vstack((p,p[:1]))
    p=np.vstack((c[:1],(c[:-1]+c[1:])/2,c[-1:]))
    for _ in range(it):
        q=p.copy();q[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4;p=q
    return p
def poly(res,verbose=True):
    t0=time.time();M=res['M'].astype(np.int32);h,w=M.shape;x0,y1,r=res['x0'],res['y1'],res['r'];lm=res['lm'];lm=np.unpackbits(lm)[:h*w].reshape(h,w).astype(bool) if lm.dtype==np.uint8 else lm;land=res['land'];ids=res['ids']
    zone=nd.binary_dilation(lm,iterations=6);M=np.where(zone,M,-1);M=np.pad(M,1,constant_values=-1);x0-=r;y1+=r
    i,j=np.where(M[:,1:]!=M[:,:-1]);a=np.column_stack((j+1,i,j+1,i+1));i,j=np.where(M[1:]!=M[:-1]);b=np.column_stack((j,i+1,j+1,i+1));S=np.vstack((a,b)).astype(float)
    L=shapely.line_merge(shapely.multilinestrings(S.reshape(-1,2,2)));L=shapely.get_parts(L);out=[];tol=[];km=r*111;ar_=np.bincount(M[(M>=0)],minlength=len(ids))*km*km*.93;HH,WW=M.shape
    for l in L:
        c0=shapely.get_coordinates(l);k=len(c0)//2-1 if len(c0)>2 else 0;a,b=c0[k],c0[k+1];m=(a+b)/2;d=(b-a)[::-1]*[1,-1]/np.hypot(*(b-a))*.5;q=[m+d,m-d];lb=[M[min(HH-1,max(0,int(v[1]))),min(WW-1,max(0,int(v[0])))] for v in q];A_=min([ar_[v] for v in lb if v>=0] or [100.]);tol.append(min(TMAX,max(TMIN,TF*np.sqrt(A_)))/111)
        c=smooth(c0,3);out.append(shapely.linestrings(np.column_stack((x0+c[:,0]*r,y1-c[:,1]*r))))
    out=np.array(out,dtype=object);tol=np.array(tol);L=shapely.simplify(out,tol);nx=0
    for t in range(9):# lines that cross after thinning out get a finer tolerance
        T=shapely.STRtree(L);a,b=T.query(L,predicate='crosses');sb=np.where(~shapely.is_simple(L))[0];bad=np.unique(np.concatenate((a,b,sb)))
        if not len(bad):break
        nx+=len(bad);tol[bad]*=.45;L[bad]=shapely.simplify(out[bad],tol[bad]) if t<7 else out[bad]
    # the site draws borders as soft curves that cut the corners: the corner points move out by half of that cut
    V=[shapely.get_coordinates(l) for l in L];W=np.array([shapely.linestrings(v+.5*(ctrl(v)-v)) if len(v)>2 else l for v,l in zip(V,L)],dtype=object);nb=0
    for t in range(6):
        T=shapely.STRtree(W);a,b=T.query(W,predicate='crosses');bad=np.unique(np.concatenate((a,b,np.where(~shapely.is_simple(W))[0])))
        if not len(bad):break
        nb+=len(bad);W[bad]=L[bad]
    L=W
    n1=shapely.get_num_coordinates(L).sum();U=shapely.union_all(L);F=np.array(list(polygonize(shapely.get_parts(U))),dtype=object);p=shapely.point_on_surface(F);cx=((shapely.get_x(p)-x0)/r).astype(int);cy=((y1-shapely.get_y(p))/r).astype(int);lab=M[np.clip(cy,0,M.shape[0]-1),np.clip(cx,0,M.shape[1]-1)]
    G={}
    for k in np.unique(lab[lab>=0]):
        g=shapely.union_all(F[lab==k]);G[ids[k]]=g
    # what the smoothing left without a seat goes to the longest neighbour inside the land
    bad=F[lab<0];bad=bad[shapely.intersects(bad,land)] if len(bad) else bad
    A={};
    for k,g in G.items():
        q=shapely.intersection(g,land);q=[s for s in shapely.get_parts(q) if s.geom_type=='Polygon'];A[k]=shapely.multipolygons(q) if q else None
    # land that fell to nobody goes to the seat it touches most
    k_=[k for k in A if A[k] is not None];rest=shapely.difference(land,shapely.union_all([A[k] for k in k_]));left=0;T=shapely.STRtree([A[k] for k in k_])
    for q in shapely.get_parts(rest):
        if q.geom_type!='Polygon' or q.area<1e-8:continue
        b_=shapely.buffer(q,2e-6);c=T.query(b_);c=c if len(c) else [T.nearest(q)];i_=max(c,key=lambda n:shapely.length(shapely.intersection(q.exterior,shapely.buffer(A[k_[n]],2e-6))));A[k_[i_]]=shapely.union_all([A[k_[i_]],shapely.buffer(q,1e-7)]);left+=q.area
    for k in k_:
        q=[s for s in shapely.get_parts(shapely.intersection(A[k],land)) if s.geom_type=='Polygon'];A[k]=shapely.multipolygons(q)
    miss=[i for i in ids if A.get(i) is None];ar=sum(shapely.area(v) for v in A.values() if v is not None)
    if verbose:print(res['st'],'arcs',len(L),'finer',nx,'still crossing',len(bad),'kept plain',nb,'points',int(n1),'faces',len(F),'seats',len(A),'missing',miss,'to neighbours km2',round(left*11600,2),'area/land',round(ar/land.area,5),'s',round(time.time()-t0),flush=True)
    return A
def run(st):
    r=pickle.load(open(B+f'out12/rd/{st}_r.pkl','rb'));A=poly(r);pickle.dump(A,open(B+f'out12/rd/{st}_g.pkl','wb'),protocol=5)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(int(os.environ.get('NP','4')),maxtasksperchild=1) as p:p.map(run,sys.argv[1:],chunksize=1)
