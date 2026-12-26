# ps8.py : stations heaped on places with hardly any people, although read as degrees and minutes they stand in a fitting town -> out12/ps8.pkl
import pickle,os,numpy as np,shapely,pandas as pd,collections
from multiprocessing import Pool
B='./'
def one(st):
    D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));U=D['u'];g=shapely.make_valid(np.array(U.g.values,dtype=object));T=shapely.STRtree(g);pop=U['pop'].values.astype(float)
    w=np.where(np.char.startswith(ST_,st+'-'))[0];x,y=P2[w,0],P2[w,1]
    def pl(a,b):
        u=np.full(len(a),-1);i,j=T.query(shapely.points(a,b),predicate='intersects');u[i]=j;return u
    area=shapely.area(g)*11600;u0=pl(x,y);n=np.bincount(u0[u0>=0],minlength=len(U));cap=pop/950;over=(n>2.6*cap+6);z=np.where((u0>=0)&over[np.maximum(u0,0)])[0];res=[]
    if not len(z):return st,0,res
    ow=G[sid[w]];best=np.zeros(len(z));br=np.zeros(len(z),int);cand=[]
    for k,r in enumerate(('dms','dms lat','dms lon')):
        a,b=TT[r][0][w[z]],TT[r][1][w[z]];ch=np.hypot(a-x[z],b-y[z])>.004;u=pl(a,b);pt=shapely.points(a,b);d=shapely.distance(ow[z],pt)*108;c=np.where(u>=0,cap[np.maximum(u,0)],0);l=np.where(u>=0,n[np.maximum(u,0)],0);sc=np.where(ch&(u>=0)&(d<4),np.minimum(c,40)/(1+l*.6),0);cand.append((a,b,u,sc,d,c))
    S=np.array([c[3] for c in cand]);b=S.argmax(0);s=S.max(0)
    # place by place: most of a heap must gain, not single stations
    df=pd.DataFrame(dict(u=u0[z],b=b,s=s));q0=(cap[u0[z]]/(1+n[u0[z]]*.6))
    df['win']=s>np.maximum(4*q0,.35)
    for u,h in df.groupby('u'):
        ok=h.win;f=ok.mean();r=h.b[ok].mode()
        if f<.5 or ok.sum()<5:continue
        k=int(r.iloc[0]);i=h.index.values[(h.win&(h.b==k)).values]
        mt=collections.Counter(cand[k][2][i].tolist());fit=sum(m for t,m in mt.items() if n[t]+m<=2.6*cap[t]+4)
        if fit<.7*len(i) or len(i)<6:continue
        tg=collections.Counter(U.tv_name.iloc[t] for t in cand[k][2][i]).most_common(2);res.append((len(i),len(h),U.tv_name.iloc[u],int(pop[u]),('dms','dms lat','dms lon')[k],tg,collections.Counter(nm[sid[w[z[t]]]] for t in i).most_common(2),w[z[i]],cand[k][0][i],cand[k][1][i]))
    return st,int(over.sum()),res
sid,hit,P2=pickle.load(open(B+'out12/ps6.pkl','rb'));ok,K,M,T0=pickle.load(open(B+'out12/ps5.pkl','rb'));G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'));G=np.array(G,dtype=object);nm=[p['i'] for p in pr];ST_=np.array([nm[s] if s>=0 else '' for s in sid]);TT={}
for r in('dms','dms lat','dms lon'):
    a=np.full(len(sid),np.nan);b=a.copy();a[ok],b[ok]=T0[r];TT[r]=(a,b)
if __name__=='__main__':
    S=sorted(f[:2] for f in os.listdir(B+'out12/rd') if f.endswith('_g.pkl'))
    with Pool(4) as p:R=p.map(one,S,chunksize=1)
    N=P2.copy();mv=np.zeros(len(P2),bool)
    for st,o,L in R:
        c=sum(l[0] for l in L);print(st,'crowded places',o,'explained',len(L),'stations',c)
        for l in sorted(L,key=lambda l:-l[0])[:4 if c>60 else 1]:print('    ',l[:7])
        for l in L:N[l[7],0]=l[8];N[l[7],1]=l[9];mv[l[7]]=True
    print('stations moved',mv.sum());T=shapely.STRtree(G);h2=hit.copy();i=np.where(mv)[0];a,b=T.query(shapely.points(N[i]),predicate='intersects');h=np.full(len(i),-1);h[a]=b;h2[i]=h;print('inside own outline before',(hit[i]==sid[i]).mean(),'after',(h==sid[i]).mean());pickle.dump((sid,h2,N),open(B+'out12/ps8.pkl','wb'),protocol=5)
