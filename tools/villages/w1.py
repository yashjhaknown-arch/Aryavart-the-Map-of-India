# district labels (all states), centroids -> out/w1.pkl
import sys,pandas as pd,numpy as np,shapely,re,collections,time
from scipy.spatial import cKDTree
T=time.time();B=sys.argv[1];M=pd.read_pickle(B+'/out/all.pkl');g=shapely.from_wkb(M.geometry.values);M['g']=g;M=M.drop(columns='geometry')
c=shapely.centroid(g);M['x']=shapely.get_x(c);M['y']=shapely.get_y(c)
ST={'JAMMU & KASHMIR':'jk','LADAKH':'la','HIMACHAL PRADESH':'hp','PUNJAB':'pb','CHANDIGARH':'ch','UTTARAKHAND':'uk','HARYANA':'hr','DELHI':'dl','RAJASTHAN':'rj','UTTAR PRADESH':'up','BIHAR':'br','SIKKIM':'sk','ARUNACHAL PRADESH':'ar','NAGALAND':'nl','MANIPUR':'mn','MIZORAM':'mz','TRIPURA':'tr','MEGHALAYA':'ml','ASSAM':'as','WEST BENGAL':'wb','JHARKHAND':'jh','ODISHA':'od','CHHATTISGARH':'cg','MADHYA PRADESH':'mp','GUJARAT':'gj','DADRA,NAGAR HAVELI,DAMAN & DIU':'dn','MAHARASHTRA':'mh','ANDHRA PRADESH':'ap','TELANGANA':'ts','KARNATAKA':'ka','GOA':'ga','LAKSHADWEEP':'ld','KERALA':'kl','TAMIL NADU':'tn','PUDUCHERRY':'py','ANDAMAN & NICOBAR':'an'}
CD={'01':('jk','la'),'28':('ap','ts'),'25':('dn',),'26':('dn',)};own=collections.defaultdict(collections.Counter)
M['st']=M.stname.map(ST)
for a,b in zip(M.pc11_s_id,M.st):
  if isinstance(b,str): own[a][b]+=1
ok={a:CD.get(a) or (own[a].most_common(1)[0][0],) for a in own};print({a:v for a,v in ok.items() if len(v)>1})
bad=[not(isinstance(s,str) and s in ok[a]) for a,s in zip(M.pc11_s_id,M.st)];M.loc[bad,['st','dtname']]=None
n=M.groupby(['st','dtname']).size();mx=n.groupby(level=1).max();dl=[k for k,v in n.items() if (v<100 and mx[k[1]]>v) or k[1] in('Disputed','Koch Bihar','Mirpur','Muzaffarabad')]
print('stray labels',len(dl),n[dl].sum());dl=set(dl)
lab=np.array([f'{s}|{d}' if isinstance(d,str) and (s,d) not in dl else '' for s,d in zip(M.st,M.dtname)],object)
cd=M.pc11_s_id.values;xy=np.c_[M.x*.92,M.y];
# only strays and blanks take the label of the nearest labelled village in the same census state
for a in np.unique(cd):
  k=(cd==a)&(lab!='');e=np.where((cd==a)&(lab==''))[0]
  if len(e): lab[e]=lab[k][cKDTree(xy[k]).query(xy[e])[1]]
M['lab']=lab;M['sd']=M.pc11_s_id+M.pc11_d_id+M.pc11_sd_id;k=~M.st.isin(['up','br'])
M['lg']=M.district_name.where(M.district_name.notna(),'');q=M[M.pc11_d_id!='000'].groupby(['sd','lg']).lab.agg(lambda s:s.value_counts().index[0]);old=lab.copy();up=np.array([l[:2] in('up','br') for l in lab]);nl=pd.Series(list(zip(M.sd,M.lg))).map(q.to_dict()).values
lab=np.where(up|pd.isna(nl),lab,nl).astype(object);print('sub-district vote changed',(lab!=old).sum())
nn=cKDTree(xy).query(xy,k=17,workers=4)[1][:,1:];ch=0
for _ in range(3):
  u,iv=np.unique(lab,return_inverse=True);L=iv[nn];same=(L==iv[:,None]).sum(1);new=lab.copy()
  for i in np.where(same<=4)[0]:
    q=collections.Counter(L[i][cd[nn[i]]==cd[i]])
    if q and q.most_common(1)[0][1]>=9 and u[q.most_common(1)[0][0]]!=lab[i]: new[i]=u[q.most_common(1)[0][0]];ch+=1
  lab=new
M['st']=[l.split('|')[0] for l in lab];M['dt']=[l.split('|')[1].strip() for l in lab];z=M.groupby(['st','dt']).size();print('relabelled',ch,'districts',len(z),z.groupby(level=0).size().to_dict());print(z[z<30].to_dict())
for a,(q,n) in {'518':('mh','Mumbai'),'519':('mh','Mumbai'),'536':('ts','Hyderabad'),'634':('py','Yanam'),'636':('py','Mahe'),'637':('py','Karaikal'),'635':('py','Puducherry'),'342':('wb','Kolkata')}.items():
  k=M.pc11_d_id.astype(str).str.zfill(3)==a;print(a,n,k.sum(),M.tv_name[k].head(2).tolist());M.loc[k,'st']=q;M.loc[k,'dt']=n
M['gp']=M.lgd_gp_code.where(M.lgd_gp_code.notna(),M.GP_CODE).astype(str).str.split('.').str[0];M['gp2']=M.GP_CODE.astype(str).str.split('.').str[0]
print(M.groupby('st').lgd_gp_code.apply(lambda s:round(s.notna().mean(),2)).to_dict());drop=(M.pc11_d_id=='000')&(M.st!='up')&(M.st!='br');print('unnamed areas left out',drop.sum());M=M[~drop].reset_index(drop=True);M.to_pickle(B+'/out/w1.pkl');print(time.time()-T)
