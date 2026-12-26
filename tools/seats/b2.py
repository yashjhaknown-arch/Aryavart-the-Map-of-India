# step 2: census estimate for redrawn/unmatched seats, 2011 district, pre-2008 predecessor
import pickle,sys,json,re,numpy as np,pandas as pd,shapely,shapefile,time
from shapely.geometry import shape
from shapely.strtree import STRtree
import pyarrow.parquet as pq
from multiprocessing import Pool
T=time.time();B=sys.argv[1];D=B+'/dl/';DV=D+'Divesh-Kumar-Chordia__india-delimitation-map/data/'
S,seats=pickle.load(open(B+'/out/s1.pkl','rb'))
V=pq.read_table(D+'rel/villages.parquet',columns=['t_pop2011','Long','Lat']).to_pandas()
V=V[(V.t_pop2011>0)&V.Lat.between(6,38)];pts=shapely.points(V.Long.values,V.Lat.values);vp=V.t_pop2011.values.astype(float)
VT=STRtree(pts)
def est(c):
  s=S[c];X=[x for x in seats if x['st']==c];G=np.array([x['g'] for x in X],object)
  Z=json.load(open(DV+'st/'+s.lower().replace(' & ','-').replace(' ','-')+'.json'))['acNew']
  zg=np.array([shapely.make_valid(shape(f['geometry'])) for f in Z],object);zp=[f['properties'] for f in Z]
  W=np.zeros((len(Z),len(X)))
  tr=STRtree(list(G));q=tr.query(zg,predicate='intersects');np.add.at(W,(q[0],q[1]),shapely.area(shapely.intersection(zg[q[0]],G[q[1]])))
  far=W.sum(1)==0
  for z in np.where(far)[0]: W[z,tr.nearest(zg[z])]=1
  W/=W.sum(1,keepdims=True)
  P=np.zeros_like(W);a=VT.query(zg,predicate='contains');b=tr.query(pts[a[1]],predicate='within')
  np.add.at(P,(a[0][b[0]],b[1]),vp[a[1][b[0]]])
  ps=P.sum(1,keepdims=True);u=np.array([p['urb']/100 for p in zp])[:,None]
  zpop=np.array([p['pop'] for p in zp],float)[:,None]
  ok=ps>.3*zpop*(1-u)
  P=np.where(ok,(1-u)*P/np.where(ps==0,1,ps)+u*W,W)
  pop=zpop[:,0]@P
  agg=lambda v:np.divide((np.array(v,float)*zpop[:,0])@P,pop,where=pop>0,out=np.zeros_like(pop))
  cols={k:agg([p[k] for p in zp]) for k in('sc','st','lit','urb')};fem=agg([p['sr']/(1000+p['sr']) for p in zp]);rel=[agg([p['rel'][i] for p in zp]) for i in range(7)]
  return c,[dict(pop=int(pop[i]),sc=round(cols['sc'][i],1),st=round(cols['st'][i],1),lit=round(cols['lit'][i],1),sr=int(round(1000*fem[i]/(1-fem[i]))) if 0<fem[i]<1 else 0,urb=round(cols['urb'][i],1),rel=[round(x[i],1) for x in rel]) for i in range(len(X))]
def dist():
  r=shapefile.Reader(D+'datameet__maps/Districts/Census_2011/2011_Dist.shp',encoding='latin1');g=[];n=[]
  for x in r.iterShapeRecords():
    if int(x.record['censuscode'] or 0)>0: g.append(shapely.make_valid(shapely.simplify(shape(x.shape),.003)));n.append((x.record['DISTRICT'],x.record['ST_NM'],int(x.record['censuscode'])))
  return g,n
if __name__=='__main__':
  need=sorted({x['st'] for x in seats if not x['cen']});test=['br','rj','kl']
  with Pool() as p: E=dict(p.map(est,need+[t for t in test if t not in need],chunksize=1))
  for c,e in E.items():
    X=[x for x in seats if x['st']==c]; er=[abs(a['pop']/x['cen']['pop']-1) for a,x in zip(e,X) if x['cen'] and x['cen']['pop']]
    ds=[abs(a['sc']-x['cen']['sc']) for a,x in zip(e,X) if x['cen']]
    k=0
    for a,x in zip(e,X):
      if not x['cen']: x['cen']=a;x['est']=1;k+=1
    print(c,'estimated',k,'| check vs direct: median pop err %.1f%%, p90 %.1f%%, SC pts %.1f'%(np.median(er)*100,np.percentile(er,90)*100,np.median(ds)) if er else '', 'state pop',sum(x['cen']['pop'] for x in X))
  dg,dn=dist();tr=STRtree(dg);rp=[x['g'].representative_point() for x in seats]
  for x,j in zip(seats,tr.query_nearest(rp,all_matches=False)[1]): x['dist']=dn[j]
  # pre-2008 seats
  r=shapefile.Reader(D+'skthewimp__india-constituency-maps/pre2008/assembly/india_assembly.shp',encoding='latin1')
  R=[x for x in r.iterShapeRecords()];og=np.array([shapely.make_valid(shapely.simplify(shape(x.shape),.0015)) for x in R],object)
  G=np.array([x['g'] for x in seats],object);tr=STRtree(list(og));q=tr.query(G,predicate='intersects')
  a=shapely.area(shapely.intersection(G[q[0]],og[q[1]]));ga=shapely.area(G)
  for x in seats: x['pre']=[]
  for i,j,s in zip(q[0],q[1],a):
    if s/ga[i]>.03: seats[i]['pre'].append((round(float(s/ga[i]),3),R[j].record['ST_CODE'],int(R[j].record['AC_NO']),R[j].record['AC_NAME']))
  for x in seats: x['pre'].sort(reverse=True)
  print('no predecessor',sum(1 for x in seats if not x['pre']),'median top overlap',np.median([x['pre'][0][0] for x in seats if x['pre']]))
  pp=sorted(seats,key=lambda x:x['cen']['pop']);print([(x['st'],x['name'],x['cen']['pop'],x.get('est')) for x in pp[:12]+pp[-12:]])
  print(seats[2000]['name'],seats[2000]['pre'],seats[2000]['dist'],seats[2000]['cen'])
  pickle.dump((S,seats),open(B+'/out/s2.pkl','wb'));print(time.time()-T)
