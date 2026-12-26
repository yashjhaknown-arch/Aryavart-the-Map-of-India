# clean single lines for display: dual carriageways and double tracks collapsed to one
import pickle,collections,shapely,numpy as np,time,sys
from multiprocessing import Pool
T0=time.time();S=pickle.load(open('out/dv/lines.pkl','rb'));IND=pickle.load(open('out/ind.pkl','rb'))
FX=.92
def m(g):return shapely.transform(g,lambda c:np.c_[c[:,0]*FX,c[:,1]]*111.32)
def b(g):return shapely.transform(g,lambda c:np.c_[c[:,0]/FX,c[:,1]]/111.32)
def one(a):
    key,wk,w,mn=a;g=m(shapely.from_wkb(wk));u=shapely.line_merge(shapely.union_all(g));L=sorted((x for x in shapely.get_parts(u) if x.length>mn),key=lambda x:-x.length)[:400];keep=[];cov=None
    for l in L:
        r=l if cov is None else shapely.difference(l,cov)
        ps=[p for p in shapely.get_parts(shapely.line_merge(r) if r.geom_type.startswith('Multi') else r) if p.length>mn]
        if ps:
            keep+=ps;c=shapely.buffer(shapely.union_all(ps),w,quad_segs=2);cov=c if cov is None else shapely.union(cov,c)
    return key,[shapely.to_wkb(b(k)) for k in keep]
G=collections.defaultdict(list)
for k,n,ref,g in S:
    if k=='n':G['nh',ref or n or '-'].append(g)
    elif k=='x':G['xp',n or '-'].append(g)
    elif k in('nu','xu'):G['bu',n or '-'].append(g)
    elif k=='r':G['rf' if ('freight corridor' in n.lower() or n=='WDFC') else 'rl',n if 'freight corridor' in n.lower() else '-'].append(g)
    elif k=='ru':G['rb',n or '-'].append(g)
    else:G['mt',n or '-'].append(g)
# unnamed groups: split into connected clusters so every job stays small
J=[]
for (c,n),L in G.items():
    if len(L)>250 or n=='-':
        g=m(shapely.from_wkb(L));cx=np.floor(shapely.get_coordinates(shapely.centroid(g))/(70 if c in('rl','nh') else 200)).astype(int);Q=collections.defaultdict(list)
        for i,q in enumerate(map(tuple,cx)):Q[q].append(L[i])
        for q,l in Q.items():J.append(((c,n,q),l,.16 if c in('rl','rb') else .12,.4 if c in('rl','nh') else .25))
    else:J.append(((c,n,0),L,.16 if c in('rl','rb','rf') else .12,.4 if c=='nh' else .25))
J.sort(key=lambda j:-len(j[1]));print(len(J),len(J[0][1]),flush=True)
if __name__=='__main__':
    with Pool(4) as p:R=p.map(one,J,chunksize=4)
    print('lines',round(time.time()-T0),flush=True)
    ind=IND if hasattr(IND,'geom_type') else shapely.union_all(IND);shapely.prepare(ind);BI=shapely.simplify(shapely.buffer(ind,.005),.002);shapely.prepare(BI);O=collections.defaultdict(list)
    for (c,n,q),K in R:O[c,n]+=K
    out={}
    for (c,n),K in O.items():
        g=shapely.from_wkb(K);ins=shapely.contains_properly(ind,g);g=np.r_[g[ins],shapely.intersection(g[~ins],BI)] if (~ins).any() else g;g=[x for x in g if not x.is_empty]
        if g:out[c,n]=[x for x in shapely.get_parts(shapely.line_merge(shapely.union_all(g))) if x.length>0]
    pickle.dump(out,open('out/dv/disp.pkl','wb'));t=collections.Counter()
    for (c,n),K in out.items():t[c]+=sum(m(k).length for k in K)
    print({k:round(v) for k,v in t.items()},len(out),round(time.time()-T0))
