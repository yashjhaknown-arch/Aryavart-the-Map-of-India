# growth 2001-2011: three readings of every unchanged district (district table of 2001, growth stated in print, sum of its villages and towns)
import sys,pickle,numpy as np,pandas as pd,collections as C
B='./';sys.path.insert(0,B);import pk
T,W=pickle.load(open(B+'au/wg.pkl','rb'));st=pickle.load(open(B+'au/stated.pkl','rb'));H=pickle.load(open(B+'au/hist.pkl','rb'))
one,m=pickle.load(open(B+'au/one.pkl','rb'));m=dict(m);m['mh-mumbai']=None
U,T1,S1=pickle.load(open(B+'au/p01.pkl','rb'))
AC,X,TT,FL=pickle.load(open(B+'out12/ac_m.pkl','rb'))
R=pd.read_parquet(B+'shrug/pca.parquet',columns=['shrid2']);tv=R.shrid2.str[-6:];dc=R.shrid2.str[6:9].astype(int);D=pd.Series(dc.values,index=tv.values);D=D[~D.index.duplicated()]
X=X[~X.index.duplicated()];X['d']=D.reindex(X.index);print('places without district',X.d.isna().sum(),X[X.d.isna()].p.sum())
G=X.groupby('d')[['p','p0','p1']].sum();G['g']=100*(G.p1/G.p0-1);G['c']=G.p1/G.p
F=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id').pc11_pca_tot_p
out={}
for d,q in m.items():
    if q is None:continue
    k=f'{q:03d}';p=F[q];t=100*(p/T1[U[k]]-1) if k in U and U[k] in T1 else None
    s=G.g.get(q) if G.c.get(q,0)>=.9 else None
    w=(st.get(d) or [])+[100*(p/a-1) for a,_ in H.get(d,[])]
    out[d]=(t,s,w,G.c.get(q,0),q)
def near(a,b,e=.5):return a is not None and b is not None and abs(a-b)<=e
n=C.Counter();keep={};bad=[]
for d,(t,s,w,c,q) in out.items():
    wt=any(near(t,x) for x in w);ws=any(near(s,x) for x in w);ts=near(t,s)
    n[(t is not None,s is not None,bool(w),wt,ws,ts)]+=1
    if wt or ts:keep[d]=t
    elif ws:keep[d]=s
    else:bad.append((d,t and round(t,2),s and round(s,2),[round(x,2) for x in w],round(c,2)))
for k,v in n.most_common():print('table,sum,stated | table=stated, sum=stated, table=sum',k,v)
print('kept',len(keep),'not proved',len(bad))
for b in bad:print(*b)
pickle.dump((keep,G,out),open(B+'au/g3.pkl','wb'))
