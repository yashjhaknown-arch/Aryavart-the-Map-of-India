# census rows joined to the places of the map -> out/cj.pkl
import pandas as pd,numpy as np,gzip,pickle,sys
sys.argv=['','.','x'];sys.path.insert(0,'.')
from w5c import vi
M=pd.read_pickle('out/w1.pkl');p=pd.read_parquet('shrug/pca.parquet');v=pd.read_parquet('shrug/vd.parquet')
r=pd.read_csv('shrug/pc-keys/pc11r_shrid_key.csv',dtype=str);u=pd.read_csv('shrug/pc-keys/pc11u_shrid_key.csv',dtype=str)
K=pd.concat([r[['shrid2','pc11_village_id','pc11_pca_tot_p']].set_axis(['s','t','kp'],axis=1),u[['shrid2','pc11_town_id','pc11_pca_tot_p']].set_axis(['s','t','kp'],axis=1)]);K['n']=K.groupby('s').t.transform('size');print(K.t.duplicated().sum())
J=M[['tv','st','dt','t_pop2011']].merge(K.drop_duplicates('t'),left_on='tv',right_on='t',how='left').merge(p,left_on='s',right_on='shrid2',how='left').merge(v,on='shrid2',how='left',suffixes=('','_v'))
print(len(J),J.s.isna().sum(),(J.n>1).sum(),'pop differs',((J.n==1)&(J.tot_p-J.t_pop2011).abs().gt(0)).sum(), 'no key by state',J[J.s.isna()].st.value_counts().head(8).to_dict(),'pop in no key',J[J.s.isna()].t_pop2011.sum())
J.to_pickle('out/cj.pkl')
