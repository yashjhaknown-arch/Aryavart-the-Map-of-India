# every post office -> the seat, Lok Sabha seat, district and state its point lies in
import csv,sys,json,pickle,re,collections,numpy as np
src,site,out=sys.argv[1:4]
CODE={'ANDHRA PRADESH':'ap','TELANGANA':'ts','MAHARASHTRA':'mh','UTTAR PRADESH':'up','TAMIL NADU':'tn','RAJASTHAN':'rj','KARNATAKA':'ka','BIHAR':'br','GUJARAT':'gj','WEST BENGAL':'wb','MADHYA PRADESH':'mp','ODISHA':'od','KERALA':'kl','CHHATTISGARH':'cg','ASSAM':'as','PUNJAB':'pb','JHARKHAND':'jh','HIMACHAL PRADESH':'hp','UTTARAKHAND':'uk','HARYANA':'hr','JAMMU AND KASHMIR':'jk','TRIPURA':'tr','MANIPUR':'mn','DELHI':'dl','MEGHALAYA':'ml','MIZORAM':'mz','NAGALAND':'nl','ARUNACHAL PRADESH':'ar','GOA':'ga','SIKKIM':'sk','LADAKH':'la','ANDAMAN AND NICOBAR ISLANDS':'an','PUDUCHERRY':'py','CHANDIGARH':'ch','THE DADRA AND NAGAR HAVELI AND DAMAN AND DIU':'dn','LAKSHADWEEP':'ld'}
def fl(x):
    try:v=float(x);return v if v==v else 0.
    except:return 0.
R=[]
for r in csv.DictReader(open(src,encoding='utf8',errors='replace')):
    la,lo=fl(r['Latitude']),fl(r['Longitude'])
    if 67<la<98 and 6<lo<38:la,lo=lo,la
    if not(6<la<38 and 67<lo<98):la=lo=0.
    if re.fullmatch(r'\d{6}',r['Pincode']):R.append((r['Pincode'],r['OfficeName'].strip(),r['OfficeType'],r['Delivery']=='Delivery',r['District'].strip(),CODE.get(r['StateName'].strip(),'?'),la,lo))
P=np.array([(r[7],r[6]) for r in R])
def topo(f):
    t=json.load(open(f));sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate'];A=[]
    for a in t['arcs']:
        a=np.cumsum(np.array(a,float),0);A.append(np.c_[a[:,0]*sx+tx,a[:,1]*sy+ty])
    def ring(l):
        o=[]
        for k,i in enumerate(l):
            a=A[i] if i>=0 else A[~i][::-1];o.append(a if not k else a[1:])
        return np.concatenate(o)
    G={}
    for k,v in t['objects'].items():
        G[k]=[(g.get('properties') or {},[ring(q) for poly in ([g['arcs']] if g['type']=='Polygon' else g['arcs'] if g['type']=='MultiPolygon' else []) for q in poly],g.get('id')) for g in v['geometries']]
    return G
o=np.argsort(P[:,0]);X=P[o]
def locate(G):
    r=np.full(len(P),-1)
    for n,(p,rings,_) in enumerate(G):
        if not rings:continue
        V=np.concatenate(rings);x0,y0=V.min(0);x1,y1=V.max(0);a,b=np.searchsorted(X[:,0],[x0,x1+1e-9]);c=o[a:b];c=c[(P[c,1]>=y0)&(P[c,1]<=y1)]
        if not len(c):continue
        q=P[c];ins=np.zeros(len(c),bool)
        for v in rings:
            xa,ya=v[:-1].T;xb,yb=v[1:].T
            for s in range(0,len(c),4000):
                px,py=q[s:s+4000].T;m=(ya[None]>py[:,None])!=(yb[None]>py[:,None]);d=np.where(yb==ya,1,yb-ya);xi=(xb-xa)[None]*(py[:,None]-ya[None])/d[None]+xa[None];ins[s:s+4000]^=((m&(px[:,None]<xi)).sum(1)%2).astype(bool)
        r[c[ins]]=n
    return r
S=topo(site+'/data/seats.json');D=topo(site+'/data/local.json');print({k:len(v) for k,v in D.items()},[v[0][0] for v in D.values()][:3])
dk=list(D)[0];res={k:locate(S[k]) for k in('ac','pc','st')};res['di']=locate(D[dk])
for k,v in res.items():print(k,(v>=0).sum())
pickle.dump({'R':R,'P':P,**res,'ac_':[g[0] for g in S['ac']],'pc_':[g[0] for g in S['pc']],'st_':[g[0] for g in S['st']],'di_':[(g[0],g[2]) for g in D[dk]]},open(out,'wb'))
stc=[g[0]['zz'] for g in S['st']];good=sum(1 for i,r in enumerate(R) if res['st'][i]>=0 and stc[res['st'][i]]==r[5]);print('rows',len(R),'in their own state',good,collections.Counter(r[5] for r in R if r[5]=='?'))
