# which old seat covers today's seat? old maps moved onto today's outline first
import pickle,sys,re,collections,numpy as np,shapely,shapely.affinity,shapefile,time
from shapely.geometry import shape
from shapely.strtree import STRtree
from multiprocessing import Pool
B='.';sys.path.insert(0,B)
from fitlib import fit,warp
exec(open('../tools/results/nm.py').read())
code={'ap':'S01','ts':'S01','ar':'S02','as':'S03','br':'S04','ga':'S05','gj':'S06','hr':'S07','hp':'S08','jk':'S09','ka':'S10','kl':'S11','mp':'S12','mh':'S13','mn':'S14','ml':'S15','mz':'S16','nl':'S17','od':'S18','pb':'S19','rj':'S20','sk':'S21','tn':'S22','tr':'S23','up':'S24','wb':'S25','cg':'S26','jh':'S27','uk':'S28','dl':'U05','py':'U07','ch':'U02','an':'U01','dn':'U03','ld':'U06','la':'S09'}
def newg(seats):# corrected outlines (round 12)
    import json;a=sys.argv;sys.argv=['x',B,B+'/re13'];import w10a;sys.argv=a
    t=json.load(open(B+'/re13/data/seats.json'));G=t['objects']['ac']['geometries'];Q=dict(zip([g['properties']['i'] for g in G],w10a.polys(t,G)));C={i for i in Q if i.split('-')[0] in pickle.load(open(B+'/out12/p13.pkl','rb'))[2]}|{'jh-2','jh-5','jh-3','jh-76','jh-59','jh-20','jh-57','jh-12','jh-16','jh-14','jh-70','jh-33','jh-4','jh-32','py-29','py-30','rj-17','ar-25','mn-7','mn-22','mn-24'};n=0
    for x in seats:
        i=f"{x['st']}-{x['no']}"
        if i in C and Q.get(i) is not None:x['g']=Q[i];n+=1
    print('new outlines',n)
def read(f,a,b):
    r=shapefile.Reader(B+'/'+f,encoding='latin1');return [(x.record['ST_CODE'],int(x.record[a]),x.record[b],shapely.make_valid(shapely.simplify(shape(x.shape),.0012))) for x in r.iterShapeRecords()]
def one(a):
    kind,ss=a;c=code[ss[0]];O=[o for o in G[kind+'o'] if o[0]==c];X=[x for x in G[kind] if x['st'] in ss]
    Of=[o for o in O if not(kind=='ac' and c=='S09' and 47<=o[1]<=50)];N1=collections.Counter(norm(x['name']) for x in X);by=collections.defaultdict(list)
    for o in Of:by[norm(o[2])].append(o)
    P=[(o.x,o.y,x['g'].centroid.x,x['g'].centroid.y) for x in X for q in [by.get(norm(x['name']),[])] if len(q)==1 and N1[norm(x['name'])]==1 for o in [q[0][3].centroid]]
    if kind=='ac' and ss==('py',):t,s=None,None   # four towns far apart: move with their neighbours' maps
    same=lambda og:[(o,g,x) for o,g in zip(O,og) for q in [N1x.get(norm(o[2]))] if q is not None and len(by.get(norm(o[2]),[]))==1 for x in [q]]
    N1x={norm(x['name']):x for x in X if N1[norm(x['name'])]==1}
    if kind=='ls' or c=='S09':og=[o[3] for o in O];s=[0,0,0]
    else:t,s=fit([o[3] for o in Of],[x['g'] for x in X],P);og=[warp(o[3],t) for o in O]
    keep={k:O[k][3] for k in range(len(O)) if ss==('py',) and O[k][1] in(28,29)}   # Mahe, on the other coast, is right as it was
    kx=np.cos(np.radians(np.mean([x['g'].centroid.y for x in X])))
    km=lambda g:np.array([g.centroid.x*kx,g.centroid.y])*111.2
    size=np.array([np.sqrt(x['g'].area*kx)*111.2 for x in X]);cx=np.array([km(x['g']) for x in X])
    def field(og):
        Q=same(og);A=np.array([km(g) for o,g,x in Q]).reshape(-1,2);D=np.array([km(x['g'])-km(g) for o,g,x in Q]).reshape(-1,2);return Q,A,D
    Q,A,D=field(og)
    if kind=='ac' and len(Q)>8:               # second step: small local shift, from seats that kept their name
        from scipy.spatial import cKDTree
        T=cKDTree(A);h=np.maximum(T.query(A,k=4)[0][:,3],2.5)
        def sh(p):
            d,i=T.query(p,k=min(10,len(A)));w=np.exp(-(d/np.maximum(d[:,3:4]*1.1,3))**2);v=D[i];m=np.zeros((len(p),2))
            for _ in range(6):
                r=np.hypot(*np.moveaxis(v-m[:,None],-1,0));q=w/(1+(r/(np.median(r,1)[:,None]+.3))**2);m=(q[...,None]*v).sum(1)/(q.sum(1)[:,None]+.6)
            return m
        def f(p):w=np.c_[p[:,0]*kx,p[:,1]]*111.2;w=w+sh(w);return np.c_[w[:,0]/kx,w[:,1]]/111.2
        og=[shapely.make_valid(shapely.transform(g,f)) for g in og]
    for k,g in keep.items():og[k]=g
    Q,A,D=field(og);r=np.hypot(*D.T) if len(Q) else np.zeros(0);s=s+[len(Q),round(float(np.median(r)),1) if len(Q) else None]
    T=STRtree(og);pre={};bad=set();e=dict(dl=.8,ga=.9,py=.7,tr=1.2,mn=.4,nl=.4,jh=.5,ar=1.2,hp=1.5,wb=1.8,jk=1.5,kl=1.8).get(ss[0],2.4) if kind=='ac' else 1.2
    for i,x in enumerate(X):
        g=x['g'];J=T.query(g,predicate='intersects');L=[(round(float(shapely.area(shapely.intersection(g,og[j]))/g.area),3),*O[j][:3],round(float(shapely.area(shapely.intersection(g,og[j]))/og[j].area),3)) for j in J];pre[x['st'],x['no']]=sorted((l for l in L if l[0]>.03),reverse=True)
        if pre[x['st'],x['no']]:
            j={O[q][1]:q for q in J};lo=[]
            for l in pre[x['st'],x['no']][:3]:
                m=1
                for a in range(8):
                    h=shapely.affinity.translate(g,e/111.2/kx*np.cos(a*np.pi/4),e/111.2*np.sin(a*np.pi/4));m=min(m,shapely.area(shapely.intersection(h,og[j[l[2]]]))/g.area)
                lo.append(round(float(m),3))
            pre[x['st'],x['no']]=[(*l,lo[i] if i<3 else 0) for i,l in enumerate(pre[x['st'],x['no']])]
        if len(Q):
            d=np.hypot(*(A-cx[i]).T);k=np.argsort(d)[:6]
            if np.median(r[k])>.5*size[i]:bad.add((x['st'],x['no']))
    if kind=='ac':pickle.dump([(o[0],o[1],o[2],g) for o,g in zip(O,og)],open(B+'/out12/x14/og_'+ss[0]+'.pkl','wb'))
    pos={(kind,o[0],o[1]):(o[2],g.centroid.x,g.centroid.y) for o,g in zip(O,og)}
    return kind,ss,pre,pos,s,bad
if __name__=='__main__':
    T0=time.time();S,seats=pickle.load(open(B+'/out/s3.pkl','rb'));a7,a9=[next(x for x in seats if x['st']=='jk' and x['no']==n) for n in(7,9)]
    assert a7['g'].centroid.x<a9['g'].centroid.x  # Uri lies west of Sopore: the two shapes were swapped
    for k in('g','full','cen','iou','dist','est'):
        if k in a7 or k in a9:a7[k],a9[k]=a9.get(k),a7.get(k)
    newg(seats)
    S1,ls,_=pickle.load(open(B+'/out/p1.pkl','rb'))
    G=dict(ac=seats,ls=ls,aco=read('dl/skthewimp__india-constituency-maps/pre2008/assembly/india_assembly.shp','AC_NO','AC_NAME'),lso=read('dl/skthewimp__india-constituency-maps/pre2008/parliamentary/india_parliamentary.shp','PC_NO','PC_NAME'))
    G['aco']=[o for o in G['aco'] if o[0]!='S09']+read('dl12/jk/S09_AC.shp','AC_NO','AC_NAME')
    st=sorted({x['st'] for x in seats});jobs=[('ac',('ap','ts'))]+[('ac',(s,)) for s in st if s not in('ap','ts')]+[('ls',('ap','ts'))]+[('ls',(s,)) for s in sorted({x['st'] for x in ls}) if s not in('ap','ts','la','jk')]+[('ls',('jk','la'))]
    jobs.sort(key=lambda j:-sum(1 for x in G[j[0]] if x['st'] in j[1]))
    with Pool(4) as p:R=p.map(one,jobs,chunksize=1)
    print('outline points, off before/after km, same names, their distance before/after outline km, same names, distance at the end')
    for k,s,pre,pos,i,bd in sorted(R,key=lambda r:(r[0],r[1])):print(k,'+'.join(s),i,'unsure',len(bd))
    out={k:{} for k in('ac','ls')};po={}
    bad={'ac':set(),'ls':set()}
    for k,s,pre,pos,i,bd in R:out[k].update(pre);po.update(pos);bad[k]|=bd
    pickle.dump((out,po,bad),open(B+'/out12/x14/pre14.pkl','wb'));print(len(out['ac']),len(out['ls']),round(time.time()-T0))
