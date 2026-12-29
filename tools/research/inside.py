# share of the Commission's polling stations (April 2017 list) that lie inside the outline of the seat they belong to -> inside.pkl
import pickle,numpy as np,shapely,json,collections
B='work/';G,pr=pickle.load(open(B+'out12/acgeo_e.pkl','rb'));a=pickle.load(open(B+'out12/ps8.pkl','rb'));i0,i1,xy=a[:3];print(len(G),[x.shape if hasattr(x,'shape') else type(x) for x in a],(i0==i1).mean())
G=np.array(G);[shapely.prepare(g) for g in G];ok=(i0>=0)&(xy[:,0]>60);pt=shapely.points(xy);inn=np.zeros(len(xy),bool);near=inn.copy();idx=np.flatnonzero(ok);inn[idx]=shapely.intersects(G[i0[idx]],pt[idx]);o=idx[~inn[idx]];near[idx]=True;near[o]=shapely.distance(G[i0[o]],pt[o])<.01
n=np.bincount(i0[idx],minlength=len(G));k=np.bincount(i0[idx],weights=inn[idx],minlength=len(G));q=np.bincount(i0[idx],weights=near[idx],minlength=len(G));r=k/np.maximum(n,1);r2=q/np.maximum(n,1);h=n>20
print('seats with stations',h.sum(),'inside all',inn[ok].mean(),'within 1km',near[ok].mean(),'median',np.median(r[h]),{t:int((r[h]<t).sum()) for t in(.5,.7,.8,.9,.95)},{t:int((r2[h]<t).sum()) for t in(.5,.7,.8,.9,.95)})
w=np.argsort(r2+(~h)*9)[:25];print([(pr[j]['i'],pr[j]['n'],round(r[j],2),round(r2[j],2),int(n[j])) for j in w]);print('no stations',[pr[j]['i'] for j in np.flatnonzero(~h)][:200].__len__(),collections.Counter(pr[j]['i'][:2] for j in np.flatnonzero(~h)))
pickle.dump({pr[j]['i']:(int(n[j]),round(float(r[j]),3),round(float(r2[j]),3)) for j in range(len(G))},open('inside.pkl','wb'))
