# all-India polygons + membership -> out/all.pkl
import sys,pandas as pd,shapely,pyarrow.parquet as pq,time
T=time.time();B=sys.argv[1];D=B+'/dl/'
P=pq.read_table(D+'rel/shrugv.parquet').to_pandas();P['tv']=P.pc11_tv_id.astype(str).str.zfill(6);print(len(P),time.time()-T)
v=pq.read_table(D+'rel/villages.parquet',columns=['vilcode11','stname','dtname','sdtname','vilname','t_pop2011','GP_CODE','GP_NAME','DT_LGD','Long','Lat','stcode11']).to_pandas()
v=v.sort_values('t_pop2011',ascending=False);v['ok']=v.vilcode11.astype(str).str.len().ge(5)&v.vilcode11.ne('000000')
x=pd.read_parquet(D+'in-rolls__lgd/data/release/lgd_village_gp_crosswalk.parquet',columns=['pc11_village_id','lgd_gp_code','gp_name','district_code','district_name','state_name','block_name','subdistrict_name'])
x=x[x.pc11_village_id.notna()];x['pc11_village_id']=x.pc11_village_id.astype(str).str.split('.').str[0].str.zfill(6);x=x.drop_duplicates('pc11_village_id')
M=P.merge(v[v.ok].drop_duplicates('vilcode11').drop(columns='ok'),left_on='tv',right_on='vilcode11',how='left').merge(x,left_on='tv',right_on='pc11_village_id',how='left')
print(len(M),M.vilcode11.notna().mean(),M.lgd_gp_code.notna().mean(),time.time()-T);M.to_pickle(B+'/out/all.pkl')
M=M.drop(columns='geometry')
print(M.groupby('pc11_s_id').agg(n=('tv','size'),j=('vilcode11',lambda s:round(s.notna().mean(),3)),town=('tv',lambda s:(s>='800000').sum()),st=('stname',lambda s:s.mode().iloc[0] if len(s.mode()) else '')).to_string())
c=M.groupby(['stname','dtname']).agg(n=('tv','size'),lg=('district_name',lambda s:s.value_counts().index[0] if s.notna().any() else None),k=('DT_LGD','nunique')).reset_index()
for s,g in c.groupby('stname'): 
  if s not in('UTTAR PRADESH','BIHAR'): print(s,len(g),'|',', '.join(f"{a}:{n}"+('' if l is None or str(l).lower()==str(a).lower() else '>'+str(l)) for a,n,l in zip(g.dtname,g.n,g.lg)))
