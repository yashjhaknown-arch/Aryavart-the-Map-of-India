# towns that lie in several sub-districts: add up all their parts -> out/cen.pkl (once; the first state is kept as out/cen_s1.pkl)
import pandas as pd,numpy as np,os,shutil
B='./';S=B+'shrug/'
if not os.path.exists(B+'out/cen_s1.pkl'):shutil.copy(B+'out/cen.pkl',B+'out/cen_s1.pkl')
D=pd.read_pickle(B+'out/cen_s1.pkl');u=pd.read_csv(S+'pc-keys/pc11u_shrid_key.csv',dtype=str);u['k']=pd.to_numeric(u.pc11_pca_tot_p).fillna(0);r=pd.read_csv(S+'pc-keys/pc11r_shrid_key.csv',dtype=str);r['k']=pd.to_numeric(r.pc11_pca_tot_p).fillna(0)
g=u.groupby('pc11_town_id').k.agg(['sum','size']);bad=[q for q in g[g['size']>1].index if q in D.index and not abs(g['sum'][q]-(D.kp[q] if D.kp[q]==D.kp[q] else 0))<1]
p=pd.read_parquet(S+'pca.parquet').set_index('shrid2');P1=pd.concat([pd.read_csv(S+f'pc-keys/pc01{x}_shrid_key.csv',usecols=['shrid2','pc01_pca_tot_p']) for x in'ru']).groupby('shrid2').pc01_pca_tot_p.sum(min_count=1);td=pd.read_csv(S+'td11/pc11_td_clean_shrid.csv').set_index('shrid2');H=['pc11_td_tot_p_%d'%y for y in range(1901,2012,10)]
MP=dict(hh='no_hh',f='tot_f',m6='m_06',f6='f_06',sc='p_sc',st='p_st',ml='m_lit',fl='f_lit',wm='tot_work_m',wf='tot_work_f',mw='mainwork_p');T=u.groupby('shrid2').k.sum().add(r.groupby('shrid2').k.sum(),fill_value=0);like=D.loc['802995']
for q in bad:
    L=u[u.pc11_town_id==q];old=D.loc[q].copy();v={c:0. for c in[*MP,'cl','al','hi','p01']};miss=0
    for s,k in zip(L.shrid2,L.k):
        if s not in p.index:miss+=k;continue
        a=p.loc[s];w=k/max(1,T[s])
        for c,b in MP.items():v[c]+=a[b]*w
        v['cl']+=(a.main_cl_p+a.marg_cl_p)*w;v['al']+=(a.main_al_p+a.marg_al_p)*w;v['hi']+=(a.main_hh_p+a.marg_hh_p)*w;x=P1.get(s,np.nan);v['p01']+=(x if x==x else 0)*w
    n=L.k.sum();f=n/(n-miss)
    for c in v:v[c]=round(v[c]*f)
    main=L.sort_values('k',ascending=False).shrid2.iloc[0]
    row=like.copy()
    for c in D.columns:
        if c in v:row[c]=v[c]
    row['kp']=row['tp']=n;row['s']=main;row['grp']=None
    if v['p01']<.2*n:row['p01']=np.nan
    for c in('nearest_town_name','nearest_town_km','census_area_ha','pop','area'):
        if c in D:row[c]=old[c]
    if main in td.index:
        row['hist']=[int(x) if x==x and x>0 else 0 for x in td.loc[main,H]]
        for c,x in dict(hos='all_hospital',bed='allh_beds',ban='bank_gov',flu='lat_flush').items():row['t_'+c]=td.loc[main].get('pc11_td_'+x,np.nan)
        if row['hist'][-1] and abs(row['hist'][-1]/n-1)>.05:row['hist'][-1]=int(n)
    else:row['hist']=old['hist'] if isinstance(old['hist'],list) else None
    D.loc[q]=row
    print(q,'people',old.kp,'->',n,'without row',miss,{c:v[c] for c in('hh','f','m6','f6','ml','fl','sc','st','wm','wf','p01')},'2001:',old.p01,'hist',row['hist'],[row.get('t_'+c) for c in('hos','bed','ban','flu')])
D.to_pickle(B+'out/cen.pkl');print(len(D),D.kp.sum())
D=pd.read_pickle(B+'out/cen.pkl')
for q in('800441','800442','800443'):
    D.at[q,'hist']=np.nan
    for c in('hos','bed','ban','flu'):D.loc[q,'t_'+c]=np.nan
for q in bad:
    h=D.at[q,'hist']
    if isinstance(h,list) and h[-1] and abs(h[-1]/D.loc[q,'kp']-1)>.05:D.at[q,'hist']=np.nan
D.to_pickle(B+'out/cen.pkl');O=pd.read_pickle(B+'out/cen_s1.pkl')
for q in bad:print(q,int(D.loc[q,'kp']),'hist',D.at[q,'hist'],'was',O.at[q,'hist'],'rur',D.at[q,'rur'],'area',D.at[q,'area'],'t',D.at[q,'t_hos'],O.at[q,'t_hos'],'grp',O.at[q,'grp'],'tp',O.at[q,'tp'])
