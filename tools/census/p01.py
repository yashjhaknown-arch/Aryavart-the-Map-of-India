# people of 2001 and 2011 in the same places, by district -> au/p01.pkl
import pandas as pd,pickle,collections,sys,numpy as np
B='./';S=B+'shrug/pc-keys/';sys.path.insert(0,B);import pk
a=pd.concat([pd.read_csv(S+f'pc01{x}_shrid_key.csv',usecols=['shrid2','pc01_state_id','pc01_district_id','pc01_pca_tot_p'],dtype={'pc01_state_id':str,'pc01_district_id':str}).assign(u=x) for x in 'ru'])
print(len(a),a.pc01_pca_tot_p.sum(),'matched to 2011',a[a.shrid2.str.startswith('11-')].pc01_pca_tot_p.sum())
st=a.groupby('pc01_state_id').pc01_pca_tot_p.sum();P=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv');s1=P.groupby('pc11_state_id').pc11_pca_tot_p.sum()
off={9:20.2,10:25.4,27:16,19:13.8,23:20.3,8:21.3,33:15.6,24:19.3,29:15.6,28:11.0,21:14.0,20:22.4,18:17.1,32:4.9,3:13.89,22:22.6,6:19.9,7:21.2,1:23.6,5:18.8,2:12.9,16:14.8,17:27.9,14:24.5,13:-0.6,30:8.2,12:26,34:28.1,15:23.5,4:17.2,11:12.9,35:6.9,31:6.3}
print([(k,int(st.get(f'{k:02d}',0)),round(100*(s1[k]/st[f'{k:02d}']-1),1),o) for k,o in off.items() if f'{k:02d}' in st.index])
# districts: 2001 district -> 2011 district by shrid
b=a[a.shrid2.str.startswith('11-')].copy();b['d11']=b.shrid2.str[6:9]
g=b.groupby(['pc01_state_id','pc01_district_id','d11']).pc01_pca_tot_p.sum().reset_index();t=a.groupby(['pc01_state_id','pc01_district_id']).pc01_pca_tot_p.sum()
one,_=pickle.load(open(B+'au/one.pkl','rb')),0
full=collections.defaultdict(list)
for (s,d),x in g.groupby(['pc01_state_id','pc01_district_id']):
    tot=x.pc01_pca_tot_p.sum()
    for q in x[x.pc01_pca_tot_p>.004*tot].d11:full[q].append((s,d,len(x[x.pc01_pca_tot_p>.004*tot])))
U={q:v[0][:2] for q,v in full.items() if len(v)==1 and v[0][2]==1};print('districts the same in 2001 and 2011',len(U))
c=pk.load('./site/data/census.json');I={k:i for i,k in enumerate(c['i'])};V=c['v'];pa=P.set_index('pc11_district_id').pc11_pca_tot_p
R=[]
for (s,_w),q in [((s,0),int(q)) for s,q in one[1].items()]:
    k=f'{q:03d}'
    if k not in U:continue
    o=100*(pa[q]/t[U[k]]-1);i=I['d-'+s];gs=100*(V['p1'][i]/V['p0'][i]-1) if V['p0'][i] else None;R.append((s,round(gs,1) if gs is not None else None,round(o,1)))
print('unchanged 2001-2011-now',len(R),'site within 1 point',sum(r[1] is not None and abs(r[1]-r[2])<=1 for r in R),'within 3',sum(r[1] is not None and abs(r[1]-r[2])<=3 for r in R));print(sorted(R,key=lambda r:-abs((r[1] or 0)-r[2]))[:30])
pickle.dump((U,{k:float(v) for k,v in t.items()},{k:float(v) for k,v in st.items()}),open(B+'au/p01.pkl','wb'))
