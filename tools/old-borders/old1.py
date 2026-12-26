# old1.py : the seats before the last redrawing on the grid of today's seats -> out12/old/<st>_o.pkl
import pickle,sys,os,time,json,collections,numpy as np,shapely
import scipy.ndimage as nd
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
import rd2
NAT=json.load(open(B+'re13/data/seats.json')) if os.path.exists(B+'re13/data/seats.json') else None
def polys(st):
    # today's seats of a state as polygons, from the site's own file
    sc=NAT['transform'];A={}
    def arc(i):
        j=~i if i<0 else i
        if j not in A:
            a=np.cumsum(np.array(NAT['arcs'][j]),0)*sc['scale']+sc['translate'];A[j]=a
        return A[j][::-1] if i<0 else A[j]
    ring=lambda r:np.vstack([arc(i) if k==0 else arc(i)[1:] for k,i in enumerate(r)])
    def sh(g):
        ps=[]
        for p in [g['arcs']] if g['type']=='Polygon' else g['arcs']:
            R=[ring(r) for r in p];R=[r for r in R if len(r)>3]
            if R:ps.append(shapely.make_valid(shapely.Polygon(R[0],R[1:])))
        return shapely.union_all(ps)
    if st is None:return sh
    return {g['properties']['i']:sh(g) for g in NAT['objects']['ac']['geometries'] if g['properties']['i'].split('-')[0]==st and g.get('arcs')}
def shp(g):return polys(None)(g)
def grid(st):
    f=B+f'out12/rd/{st}_r.pkl'
    if os.path.exists(f):
        r=pickle.load(open(f,'rb'));return {k:r[k] for k in('ids','M','x0','y1','r','lm','land')}
    P=polys(st)
    if st=='jk':# the state had four more seats, in what is Ladakh now
        q=[g for g in NAT['objects']['st']['geometries'] if g['properties'].get('zz')=='la' or g['properties'].get('i')=='la'];assert q,NAT['objects']['st']['geometries'][0]['properties'];P['jk-900']=shp(q[0])
    ids=sorted(P,key=lambda i:int(i.split('-')[1]));land=shapely.union_all([P[i].buffer(1e-6) for i in ids]);r=dict(ml=.0008,tr=.0006,sk=.0006,py=.0005,mz=.0008).get(st,.001)
    x0,y0,x1,y1=land.bounds;x0-=4*r;y1+=4*r;w=int((x1-x0)/r)+5;h=int((y1-y0)/r)+5;M=rd2.ras(np.array([P[i] for i in ids],dtype=object),np.arange(len(ids)),x0,y1,r,w,h);lm=rd2.ras(np.array([land],dtype=object),[1],x0,y1,r,w,h,0)>0
    bad=(M<0)&nd.binary_dilation(lm,iterations=7);M=np.where(bad,rd2.near(M,M<0),M);return dict(ids=ids,M=M.astype(np.int16),x0=x0,y1=y1,r=r,lm=lm,land=land)
def only(g):
    P=list(shapely.get_parts(g))
    while any(p.geom_type not in('Polygon','LineString','Point','LinearRing') for p in P):P=[q for p in P for q in shapely.get_parts(p)]
    P=[p for p in P if p.geom_type=='Polygon' and p.area>0];return shapely.multipolygons(P)
def srinagar(og):
    # the old map has these eight shapes under the wrong names: each name goes to the shape nearest to the quarter it is called after
    from scipy.optimize import linear_sum_assignment as lsa
    P={18:(74.86,34.15),19:(74.81,34.12),20:(74.775,34.115),21:(74.82,34.095),22:(74.803,34.08),23:(74.80,34.055),24:(74.87,34.06),25:(74.745,34.085)};K=[k for k,o in enumerate(og) if o[1] in P];nm={og[k][1]:og[k][2] for k in K};Z=lambda A:(A-A.mean(0))/A.std(0)
    c=Z(np.array([(og[k][3].centroid.x,og[k][3].centroid.y) for k in K]));no=sorted(P);q=Z(np.array([P[n] for n in no]));i,j=lsa(np.hypot(*(c[:,None]-q[None]).transpose(2,0,1)));og=list(og)
    for a,b in zip(i,j):k=K[a];print('Srinagar',og[k][2],'->',nm[no[b]]);og[k]=(og[k][0],no[b],nm[no[b]],og[k][3])
    return og
def one(st):
    t0=time.time();r=grid(st);M=r['M'].astype(np.int32);h,w=M.shape;lm=r['lm'];lm=np.unpackbits(lm)[:h*w].reshape(h,w).astype(bool) if lm.dtype==np.uint8 else lm;M=np.where(lm,M,-1);cy=(r['y1']-r['r']*h/2);kx=np.cos(np.radians(cy));km=r['r']*111.2;ck=km*np.sqrt(kx)
    og=pickle.load(open(B+f"out12/x14/og_{'ap' if st=='ts' else st}.pkl",'rb'));og=[(*o[:3],only(o[3])) for o in og if o[3] is not None and not o[3].is_empty]
    if st=='jk':og=srinagar(og)
    G=np.array([o[3] for o in og],dtype=object)
    O=rd2.ras(G,np.arange(len(og)),r['x0'],r['y1'],r['r'],w,h);O[M<0]=-1;miss=(M>=0)&(O<0);hole=int((miss&(nd.distance_transform_edt(M>=0)>9)).sum());O=np.where(miss,rd2.near(O,O<0),O)
    raw=O.copy();n=len(og);area=np.bincount(O[O>=0],minlength=n)*ck*ck;full=shapely.area(G)*111.2**2*kx
    # a seat of a neighbouring state that only reaches over the line: its cells go to the seats of this state
    gone=[k for k in range(n) if area[k]<.06*full[k] or area[k]<.25] if st in('ap','ts') else [k for k in range(n) if 0<area[k]<.02]
    if st in('ap','ts'):gone=[k for k in range(n) if area[k]<.35*full[k]]
    if gone:b=np.isin(O,gone);O=np.where(b,rd2.near(O,b|(O<0)),O);O[M<0]=-1
    # where the old line runs close to today's, it is the same line: narrow strips go to the seat beside them
    sl=nd.find_objects(M+1);moved=0;NM=len(r['ids'])
    for m in range(NM):
        s=sl[m] if m<len(sl) else None
        if s is None:continue
        s=tuple(slice(max(0,a.start-1),a.stop+1) for a in s);A=M[s]==m;o=O[s];k=np.unique(o[A]);
        if len(k)<2:continue
        am=A.sum()*ck*ck;rr=min(1.25,.16*np.sqrt(am));thin=np.zeros_like(A)
        for q in k:
            c=A&(o==q);l,cnt=nd.label(c)
            if not cnt:continue
            d=nd.distance_transform_edt(np.pad(c,1))[1:-1,1:-1];ix=np.arange(1,cnt+1);mx=nd.maximum(d,l,ix)*ck;sz=nd.sum(c,l,ix)*ck*ck
            for j in range(cnt):
                if mx[j]<rr and sz[j]<.22*am and sz[j]<.5*max(area[q],1e-6):thin|=l==j+1
        if not thin.any():continue
        good=A&~thin
        if not good.any():continue
        i=nd.distance_transform_edt(~good,return_distances=False,return_indices=True);o2=o.copy();o2[thin]=o[i[0],i[1]][thin];moved+=int((o2!=o).sum());O[s]=o2
    # a small seat must not dissolve in its neighbours that way
    a1=np.bincount(O[O>=0],minlength=n)*ck*ck;back=[k for k in range(n) if k not in gone and a1[k]<.6*area[k]]
    for k in back:O[(raw==k)&(M>=0)]=k
    # crumbs of a seat that lie apart from it
    sl=nd.find_objects(O+1);cr=0;bad=np.zeros_like(O,bool)
    for q in range(n):
        s=sl[q] if q<len(sl) else None
        if s is None:continue
        c=O[s]==q;l,cnt=nd.label(c,np.ones((3,3)))
        if cnt<2:continue
        sz=np.bincount(l.ravel())[1:]*ck*ck
        for j in range(cnt):
            if sz[j]<min(12.,.06*sz.max()):bad[s]|=l==j+1;cr+=1
    # only crumbs beside another seat; islands stay
    if bad.any():
        o2=np.where(bad,rd2.near(O,bad|(O<0)),O);touch=nd.binary_dilation((O>=0)&~bad,iterations=3);l,cnt=nd.label(bad);ok=np.unique(l[bad&touch]);O=np.where(np.isin(l,ok[ok>0]),o2,O)
    zone=nd.binary_dilation(lm,iterations=8)&(O<0);O=np.where(zone,rd2.near(O,O<0),O)
    left=[(og[k][1],og[k][2],round(float(full[k]),1)) for k in range(n) if not (O==k).any() and area[k]>.3*full[k]] if n<130 else [(og[k][1],og[k][2],round(float(full[k]),1)) for k in np.where(np.bincount(O[O>=0],minlength=n)==0)[0] if area[k]>.3*full[k]]
    pickle.dump(dict(st=st,O=O.astype(np.int16),x0=r['x0'],y1=r['y1'],r=r['r'],lm=np.packbits(lm),land=r['land'],og=[(o[0],o[1],o[2]) for o in og],M=r['M'],ids=r['ids']),open(B+f'out12/old/{st}_o.pkl','wb'))
    return st,M.shape,'old',n,'gone over the line',len(gone) if st in('ap','ts') else [og[k][1:3] for k in gone],'holes km2',round(hole*ck*ck),'strips moved %',round(100*moved*ck*ck/(M>=0).sum()/ck/ck,1),'crumbs',cr,'put back',[og[k][2] for k in back][:9],'lost',left[:6],round(time.time()-t0)
if __name__=='__main__':
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,sys.argv[1:],chunksize=1):print(*x,flush=True)
