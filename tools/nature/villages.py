# every village of 2011 with its place, its district of today and its sown land (census) → vil.pkl
import json,math,pickle,numpy as np,pandas as pd
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from shapely import STRtree,points,make_valid
B='work/'
l=json.load(open(B+'re13/data/local.plain.json'));T=l['transform'];o=l['objects'];k=[k for k in o if len(o[k]['geometries'])>700][0];G=o[k]['geometries'];print(k,len(G))
S,t=T['scale'],T['translate'];arc=[]
for a in l['arcs']:
    x=y=0;r=[]
    for p in a:x+=p[0];y+=p[1];r.append((x*S[0]+t[0],y*S[1]+t[1]))
    arc.append(r)
def ring(I):
    r=[]
    for i in I:
        a=arc[i] if i>=0 else arc[~i][::-1];r+=a if not r else a[1:]
    return r
D=[];ids=[]
for g in G:
    P=[g['arcs']] if g['type']=='Polygon' else g['arcs'];U=[]
    for p in P:
        R=[ring(q) for q in p]
        if len(R[0])>3:U.append(make_valid(Polygon(R[0],[r for r in R[1:] if len(r)>3])))
    D.append(unary_union(U));ids.append(g['properties']['i'])
w=pd.read_pickle(B+'out12/w1s.pkl')[['x','y','st','subdistrict_name','sdtname','tv_name']];w.index=w.index.astype(str)
c=pd.read_pickle(B+'out/cen.pkl')[['s','sown','irr','tp','rur','grp']];c.index=c.index.astype(str);n=c.groupby('s').s.transform('size');c['sown']=c.sown/n;c['irr']=c.irr/n;c['tp']=c.tp/n
w=w.join(c[['sown','irr','tp','rur']]);print(w.shape,'with sown',w.sown.notna().sum(),'sum lakh ha',w.sown.sum()/1e5,w.x.describe().to_dict())
tr=STRtree(D);p=points(w.x.values,w.y.values);i,j=tr.query(p,predicate='within');d=np.full(len(w),-1);d[i]=j;m=d<0;print('outside',m.sum());nz=tr.nearest(p[m]);d[m]=nz
w['d']=[ids[q] for q in d];w.to_pickle(B+'fields/vil.pkl');pickle.dump((ids,[ (g.area,g.centroid.x,g.centroid.y) for g in D]),open(B+'fields/dis.pkl','wb'));z=w.groupby('d').sown.sum();print('districts with sown land',(z>0).sum(),'without',[i for i in ids if not z.get(i,0)>0])
