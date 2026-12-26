# rd1.py : per state, places + polling stations + present seat outlines -> out12/rd/<st>_u.pkl (tables only)
import pandas as pd,pickle,time,numpy as np,shapely,collections,sys
B='./';t0=time.time()
W=pd.read_pickle(B+'out/w1.pkl')[['tv','tv_name','g','x','y','st','sd','gp2','dt','sdtname']];print('places',len(W),round(time.time()-t0))
D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');K=D.kp.fillna(0)

W['pop']=K.reindex(W.tv.values).fillna(0).values
R=pickle.load(open(B+'out12/ps.pkl','rb'));sid,hit,P,w=pickle.load(open(B+'out12/ps7.pkl','rb'));G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'))
S=pd.DataFrame(dict(st=[r[0] for r in R],ac=[r[1] for r in R],no=[r[2] for r in R],x=P[:,0],y=P[:,1],j=sid,h=hit,w=w));S=S[S.j>=0];print('stations',len(S),'good',(S.w>0).sum())
for st,g in W.groupby('st'):
    if len(sys.argv)>1 and st not in sys.argv[1:]:continue
    s=S[S.st==st];ix=[j for j,p in enumerate(pr) if p['i'].split('-')[0]==st]
    if st=='py':ix=[j for j in ix if 79.3<shapely.centroid(G[j]).x<80.2];g=g[(g.x>79.3)&(g.x<80.2)];s=s[(s.x>79.3)&(s.x<80.2)&s.j.isin(ix)] # Mahe and Yanam, one seat each, stay as they are
    pickle.dump(dict(u=g.reset_index(drop=True),s=s.reset_index(drop=True),seats=[(j,pr[j]['i'],pr[j]['n']) for j in ix],G=[G[j] for j in ix]),open(B+f'out12/rd/{st}_u.pkl','wb'))
    print(st,'places',len(g),'stations',len(s),'seats',len(ix),'without stations',sum(1 for j in ix if not (s.j==j).any()))
print(round(time.time()-t0))
