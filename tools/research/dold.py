# districts of 2001 and 2011 (outlines) and the family tree of every district since 1951 -> data/dold.json, api/v1/district-history.csv
import json,struct,sys,csv,re,collections,openpyxl,numpy as np,shapely,os
from rapidfuzz import fuzz
R='./'
def dbf(f):
    b=open(f,'rb').read();n,h,l=struct.unpack('<IHH',b[4:12]);F=[];p=32
    while b[p]!=13:F.append((b[p:p+11].split(b'\0')[0].decode(),b[p+16]));p+=32
    out=[]
    for i in range(n):
        q=h+i*l+1;r={}
        for k,w in F:r[k]=b[q:q+w].decode('latin1').strip();q+=w
        out.append(r)
    return out
def shp(f):
    b=open(f,'rb').read();p=100;out=[]
    while p<len(b):
        l=struct.unpack('>i',b[p+4:p+8])[0]*2;q=p+8;t=struct.unpack('<i',b[q:q+4])[0]
        if t==0:out.append(None)
        else:
            np_,nn=struct.unpack('<ii',b[q+36:q+44]);parts=list(struct.unpack(f'<{np_}i',b[q+44:q+44+4*np_]))+[nn];xy=np.frombuffer(b,'<f8',2*nn,q+44+4*np_).reshape(-1,2);rg=[shapely.Polygon(xy[a:c]) for a,c in zip(parts,parts[1:]) if c-a>3];out.append(rg)
        p=q+l
    return out
def poly(r):
    def ccw(p):
        a=np.asarray(p.exterior.coords);return ((a[1:,0]-a[:-1,0])*(a[1:,1]+a[:-1,1])).sum()<0
    o=[p for p in r if not ccw(p)];h=[p for p in r if ccw(p)];g=shapely.union_all(shapely.make_valid(np.array(o)))
    return shapely.difference(g,shapely.union_all(shapely.make_valid(np.array(h)))) if h else g
def ser(g):
    out=[]
    for p in shapely.get_parts(g):
        if p.geom_type!='Polygon' or p.area<.0006 and len(shapely.get_parts(g))>1:continue
        for ring in[p.exterior]+list(p.interiors):
            a=np.round(np.asarray(ring.coords)*200).astype(int);d=np.vstack([a[:1],np.diff(a,axis=0)]);d=d[np.r_[True,(d[1:]!=0).any(1)]]
            if len(d)>3:out.append(d.ravel().tolist())
    return out
OUT={}
for y,f in((2001,'src/d01/2001_Dist'),(2011,'../dl/datameet__maps/Districts/Census_2011/2011_Dist')):
    D=dbf(f+'.dbf');G=[poly(r) if r else None for r in shp(f+'.shp')];print(y,len(D),D[0]);k=[i for i,g in enumerate(G) if g is not None];g=shapely.make_valid(np.array([G[i] for i in k]))
    s=shapely.coverage_simplify(g,.02);nk=[n for n in D[0] if n.upper() in('DISTRICT','NAME','DISTRICT_N')][0];sk=[n for n in D[0] if n.upper() in('ST_NM','STATE','ST_NAME','STATE_NAME','ST_CEN_CD')][0]
    OUT[y]=[[D[i][nk],D[i][sk],ser(x)] for i,x in zip(k,s)];print(sum(len(r[2])>0 for r in OUT[y]),len(json.dumps(OUT[y])),[r[:2] for r in OUT[y][:3]],[r[0] for r in OUT[y] if not r[2]])
json.dump(OUT,open('dold.json','w'))
