# one census row per 2011 village/town code -> out/cen.pkl (frame, groups)
import sys,pandas as pd,numpy as np,pickle
B=sys.argv[1];S=B+'/shrug/';r=pd.read_csv(S+'pc-keys/pc11r_shrid_key.csv',dtype=str);u=pd.read_csv(S+'pc-keys/pc11u_shrid_key.csv',dtype=str);C=['s','tv','kp']
K=pd.concat([r[['shrid2','pc11_village_id','pc11_pca_tot_p']].set_axis(C,axis=1),u[['shrid2','pc11_town_id','pc11_pca_tot_p']].set_axis(C,axis=1)]);K['kp']=pd.to_numeric(K.kp).fillna(0)
P1=pd.concat([pd.read_csv(S+f'pc-keys/pc01{x}_shrid_key.csv',usecols=['shrid2','pc01_pca_tot_p']) for x in'ru']).groupby('shrid2').pc01_pca_tot_p.sum(min_count=1)
p=pd.read_parquet(S+'pca.parquet').set_index('shrid2');v=pd.read_parquet(S+'vd.parquet').set_index('shrid2').drop(columns=['t_p','area']);td=pd.read_csv(S+'td11/pc11_td_clean_shrid.csv').set_index('shrid2')
X=p.join(v);X['p01']=P1.reindex(X.index)
Z=pd.DataFrame(index=X.index);o=lambda *c:X[list(c)].max(axis=1)
Z['tp']=X.tot_p
for a,b in dict(hh='no_hh',f='tot_f',m6='m_06',f6='f_06',sc='p_sc',st='p_st',ml='m_lit',fl='f_lit',wm='tot_work_m',wf='tot_work_f',mw='mainwork_p',p01='p01',sown='land_nt_swn',irr='land_src_irr',fo='land_fores').items(): Z[a]=X[b]
Z['cl']=X.main_cl_p+X.marg_cl_p;Z['al']=X.main_al_p+X.marg_al_p;Z['hi']=X.main_hh_p+X.marg_hh_p;Z['pw']=X[['power_dom_sum','power_dom_win']].mean(axis=1).where(X.power_dom>0,0)
FL=dict(pri=o('p_sch_gov_status','p_sch_priv_status'),mid=o('m_sch_gov_status','m_sch_priv_status'),sec=o('s_sch_gov_status','s_sch_priv_status'),ssc=o('s_s_sch_gov_status','s_s_sch_priv_status'),col=o('a_s_coll_gov_status','a_s_coll_priv_status'),lib=X.pub_lib,ang=o('nc_agwd','nc_icds'),
 phc=o('ph_cntr','ch_cntr'),sub=X.phs_cntr,mcw=X.mcw_cntr,hos=o('all_hosp','disp'),med=X.med_shops,
 tap=X.wat_tap_trt,tun=X.wat_tap_untrt,cow=X.wat_cov_well,unw=X.wat_uncov_well,hap=X.wat_handpump,tub=X.wat_tubewell,spr=X.wat_spring,riv=X.wat_rivcan,tan=X.wat_tnkpndlk,cld=X.san_cls_drn,opd=X.san_opn_drn,
 pow=o('power_dom','power_all'),mob=X.mobl_cov,pho=X.phone,net=X.int_caf_csc,pos=o('post_off','s_post_off'),bus=o('bus_gov','bus_priv'),rai=X.rs_fac,pav=X.rd_p_btr,awr=X.rd_all_wthr,hwy=o('rd_nhw','rd_shw'),ban=o('comm_bank','coop_bank'),atm=X.atm,pds=X.pds,mar=o('mrkt','wkl_haat'),shg=X.shg)
for k,s in FL.items(): Z['_'+k]=(s>0).astype(int)
Z['rur']=X.p_sch_gov_status.notna().astype(int)
K=K.drop_duplicates('tv');n=K.groupby('s').tv.transform('size');D=K.merge(Z,left_on='s',right_index=True,how='left').set_index('tv');D['grp']=np.where(n.values>1,D.s,None)
V=pd.read_pickle(B+'/out/vd.pkl').drop_duplicates('vlcode').set_index('vlcode');D=D.join(V[['nearest_town_name','nearest_town_km','census_area_ha','pop']],how='outer')
D['rur']=D.rur.fillna(1);D['area']=D.census_area_ha;H=['pc11_td_tot_p_%d'%y for y in range(1901,2012,10)];h=td[H];D['hist']=pd.Series({i:None for i in D.index});q=D.s.map({s:[int(x) if x==x and x>0 else 0 for x in row] for s,row in zip(h.index,h.values)});D['hist']=q
for c,x in dict(hos='all_hospital',bed='allh_beds',ban='bank_gov',flu='lat_flush').items():
  D['t_'+c]=D.s.map(td['pc11_td_'+x] if 'pc11_td_'+x in td else pd.Series(dtype=float))
D.to_pickle(B+'/out/cen.pkl');one=D.drop_duplicates('s');print(len(D),'India',one.tp.sum(),'lit',(one.ml.sum()+one.fl.sum())/(one.tp.sum()-one.m6.sum()-one.f6.sum()),'sc',one.sc.sum()/one.tp.sum(),'st',one.st.sum()/one.tp.sum(),'sex',one.f.sum()/(one.tp-one.f).sum()*1000,'2001',one.p01.sum(),'grp',D.grp.notna().sum())
print('kp vs vd pop differ',((D['pop']-D.kp).abs()>0).sum(),'only in vd',D.kp.isna().sum(),D[D.kp.isna()]['pop'].sum());rr=one[one.rur==1];print({k:round(100*(rr['_'+k]*rr.tp).sum()/rr.tp.sum(),1) for k in FL})
print(D[['sown','irr','fo','area','pw','nearest_town_km']].describe().T)
