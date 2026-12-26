# prep: polygons + GP membership for UP, Bihar
import sys,pickle,pandas as pd,shapely,pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa,time
T=time.time();b=sys.argv[1]+'/dl';f=pq.ParquetFile(b+'/rel/shrugv.parquet');L=[]
for i in range(f.num_row_groups):
  st=f.metadata.row_group(i).column(0).statistics
  if st and (st.max<'09' or st.min>'10'): continue
  t=f.read_row_group(i);t=t.filter(pc.is_in(t['pc11_s_id'],pa.array(['09','10'])));
  if t.num_rows: L.append(t.to_pandas())
P=pd.concat(L);print(P.shape,time.time()-T)
P['g']=shapely.from_wkb(P.geometry.values);P=P.drop(columns='geometry')
v=pq.read_table(b+'/rel/villages.parquet',filters=[('stcode11','in',['09','10'])]).to_pandas().drop(columns='geometry')
v=v.sort_values('t_pop2011',ascending=False).drop_duplicates('vilcode11')
P['tv']=P.pc11_tv_id.astype(str).str.zfill(6);M=P.merge(v[['vilcode11','stname','dtname','sdtname','vilname','t_pop2011','GP_CODE','GP_NAME','DT_LGD','Long','Lat']],left_on='tv',right_on='vilcode11',how='left')
print(M.groupby('pc11_s_id').agg(n=('tv','size'),joined=('GP_NAME',lambda s:s.notna().mean())),M[M.vilcode11.isna()][['tv','tv_name','pc11_d_id']].head(8).to_string(),(M.tv>='800000').sum(),v[~v.vilcode11.isin(P.pc11_tv_id)].shape)
print(M[(M.tv>='800000')][['tv_name','vilname','dtname','GP_NAME','t_pop2011']].head(6).to_string());print(M.dtname.nunique(),time.time()-T)
M.to_pickle(sys.argv[1]+'/out/vill.pkl')
