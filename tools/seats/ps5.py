# coordinates written as degrees.minutes(seconds) and similar slips, tried against the present outline of the station's own seat
import pickle,numpy as np,shapely,collections
B='./';R=pickle.load(open(B+'out12/ps.pkl','rb'));sid,hit,P=pickle.load(open(B+'out12/ps2.pkl','rb'));G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'));G=np.array(G,dtype=object)
ok=np.where((sid>=0)&np.array([r[0]!='as' for r in R]))[0];x,y=P[ok,0],P[ok,1];g=G[sid[ok]];shapely.prepare(G)
def dms(v):f=v-np.floor(v);m=np.floor(f*100+1e-7);s=(f*100-m)*100;return np.where((f<.6),np.floor(v)+m/60+np.where(s<60,s/3600,(f*100-m)/60),v)
def dmm(v):f=v-np.floor(v);return np.where(f<.6,np.floor(v)+f*100/60,v)
def dist(a,b):
    p=shapely.points(a,b);d=np.zeros(len(p));k=np.cos(np.radians(b));i=~shapely.intersects(g,p);d[i]=shapely.distance(g[i],p[i])*108;return d
T={'as is':(x,y),'dms':(dms(x),dms(y)),'dms lat':(x,dms(y)),'dms lon':(dms(x),y),'swap':(y,x)}
for a in(-1,1):
    T[f'lat{a:+d}']=(x,y+a);T[f'lon{a:+d}']=(x+a,y);T[f'dms lat{a:+d}']=(dms(x),dms(y)+a);T[f'dms lon{a:+d}']=(dms(x)+a,dms(y));T[f'dms both{a:+d}']=(dms(x)+a,dms(y)+a);T[f'both{a:+d}']=(x+a,y+a)
D={k:dist(*v) for k,v in T.items()};d0=D['as is'];print('stations',len(ok),'inside',(d0==0).mean().round(3),'within 3 km',(d0<3).mean().round(3),'3-8',((d0>=3)&(d0<8)).mean().round(3),'8+',(d0>=8).mean().round(3))
far=d0>=8;M=np.column_stack([D[k] for k in T]);b=M.argmin(1);K=list(T);print('far ones: best other reading within 2 km',collections.Counter(K[i] for i in b[far&(M.min(1)<2)]).most_common(),'none',(far&(M.min(1)>=2)).sum())
# readings per seat
c=collections.defaultdict(collections.Counter)
for s,f,i,mn in zip(sid[ok],far,b,M.min(1)):
    if f and mn<2:c[int(s)][K[i]]+=1
n=np.bincount(sid[ok],minlength=len(G));L=sorted(((sum(v.values())/n[s],pr[s]['i'],pr[s]['n'],int(n[s]),v.most_common(2)) for s,v in c.items()),reverse=True);print('seats with a fifth or more',sum(l[0]>.2 for l in L));print(L[:40])
pickle.dump((ok,K,M.astype(np.float32),{k:(v[0].astype(np.float32),v[1].astype(np.float32)) for k,v in T.items()}),open(B+'out12/ps5.pkl','wb'),protocol=5)
