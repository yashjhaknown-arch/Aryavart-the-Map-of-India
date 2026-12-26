# post-2011 facts per census place (out/s11.pkl) and totals per seat, Lok Sabha seat, district, state, India (out/s11agg.pkl)
import sys,pickle,json,numpy as np,pandas as pd
B,O=sys.argv[1:3]
D=pd.read_pickle(B+'/out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv')
a=pd.read_parquet(B+'/out/ma.parquet');a.columns=[c for c in a.columns]
CNT=dict(wt='total_hhd_having_piped_water_con',jd='total_hhd_availing_pmjdy_bank_ac',lp='total_hhd_availing_pmuy_benefits',pm='total_hhd_have_got_pmay_house',ay='total_hhd_registered_under_pmjay',nt='total_hhd_not_having_sanitary_la',sg='total_hhd_mobilized_into_shg',ku='total_hhd_with_kuccha_wall_kucch')
FLG=dict(wf='piped_water_fully_covered',rd='is_village_connected_to_all_weat',pr='internal_pucca_road',bu='public_transport',te='telephone_services',bb='is_broadband_available',cs='csc',bk='is_bank_available',bc='is_bank_buss_correspondent_with_',at='is_atm_available',ne='no_electricity',dr='closed_drainage',pd='is_pds_available',po='is_post_office_available',aw='is_aanganwadi_centre_available',sc='sub_centre')
S=pd.DataFrame(index=a.index);S['hh']=a.total_hhd.astype(float)
for k,c in CNT.items(): S[k]=np.minimum(a[c],a.total_hhd)
for k,c in FLG.items(): S['f'+k]=a[c]
p=pd.read_parquet(B+'/out/pmgsy.parquet');S=S.join(pd.DataFrame(dict(ry=pd.to_datetime(p.road_comp_date_new).dt.year,ru=pd.to_datetime(p.road_comp_date_upg).dt.year)),how='outer')
v=pd.read_csv(B+'/dl5/shr/viirs.csv',header=None,names=['s','m','t','y']);v=v.drop_duplicates(['s','y']).pivot(index='s',columns='y',values=['m','t']);L=pd.DataFrame({'l12':v['m'][2012],'l23':v['m'][2023],'lc':v['t'][2023]});S=S.join(L,how='outer')
X=S.reindex(D.s.values);X.index=D.index;X['sh']=np.where(D.grp.notna()&(D.tp>0),D.kp/D.tp,1.0);X['urb']=D.index.values>='800000';X['p']=D.kp.fillna(0).values;X.to_pickle(B+'/out/s11.pkl')
r=X[~X.urb];print('villages with survey',r.hh.notna().sum(),'of',len(r),'people covered',r.p[r.hh.notna()].sum()/r.p.sum())
# ---- totals
Y=pd.DataFrame(index=X.index);ok=X.hh.notna()&~X.urb
for k in['hh',*CNT]: Y[k]=np.where(ok,X[k].fillna(0)*X.sh,0)
Y['w']=np.where(ok,X.p,0);Y['nv']=ok.astype(float)
for k in FLG: Y['f'+k]=np.where(ok,X['f'+k].fillna(0)*X.p,0)
rur=~X.urb&(X.p>0);Y['vv']=rur.astype(float);Y['rn']=(rur&X.ry.notna()).astype(float);Y['l12']=X.l12.fillna(0)*X.sh;Y['l23']=X.l23.fillna(0)*X.sh
AC0,XX,T,FL=pickle.load(open(B+'/out/ac.pkl','rb'));m=pickle.load(open(B+'/out/ac2pc.pkl','rb'));K=pickle.load(open(B+'/out/key.pkl','rb'))
T=T[T.q.isin(Y.index)];Q=pd.DataFrame(Y.reindex(T.q).values*T.w.values[:,None],columns=Y.columns);AC=Q.groupby(T.i.values).sum()
LS=AC.assign(s=[m.get(i) for i in AC.index]).dropna(subset=['s']).groupby('s').sum()
nk=pd.Series({q:s for s,(tv,_) in K.items() for q in tv if q});nk=nk[~nk.index.duplicated()];Z=Y.assign(s=nk.reindex(Y.index).values).dropna(subset=['s'])
DS=Z.groupby('s').sum();SG=Z.assign(s=[x[:2] for x in Z.s]).groupby('s').sum();IN=Y.sum()
for q in('ch','dn','la','ld','an'):
  k=[g['properties']['i'] for g in json.load(open(O+'/data/seats.json'))['objects']['pc']['geometries'] if g['properties']['i'][:2]==q] if 1 else []
  if len(k)==1 and q in SG.index: LS.loc[k[0]]=SG.loc[q]
for i,k in(('dn-ls-2',['dn-dadra-and-nagar-haveli']),('dn-ls-1',['dn-daman','dn-diu'])):
  if all(x in DS.index for x in k): LS.loc[i]=DS.loc[k].sum()
# district survey of 2019-21 (NFHS-5): present districts take their main 2011 parent
nf=pd.read_csv(B+'/dl5/DiagnoseYourDistrict_mapthegap/pipeline/tidy/nfhs/district.csv');nf=nf[nf.indicator_id.isin(['h7','h8','h9','h10','h12','h42','h14'])].pivot_table(index='place_id',columns=['indicator_id','year'],values='value');nf.columns=[f'{a}_{b}' for a,b in nf.columns]
dd=pd.DataFrame(dict(d=D.s.str[3:9].values,p=D.kp.fillna(0).values,s=nk.reindex(D.index).values)).dropna(subset=['s']);g=dd.groupby(['s','d']).p.sum().reset_index();g['f']=g.p/g.groupby('s').p.transform('sum').replace(0,np.nan);g=g.sort_values('f').drop_duplicates('s',keep='last').set_index('s');N=nf.reindex(g.d.values);N.index=g.index;N[g.f.values<.6]=np.nan;print('NFHS districts',N.notna().any(axis=1).sum(),'of',len(N))
# Panchayat Advancement Index 2023-24
q=pd.read_parquet(B+'/dl5/in-rolls_pai/data/release/pai_gp.parquet');q=q[(q.year=='2023-2024')&q.score_available];sc=['overall_pai_score_score']+[c for i in range(1,10) for c in q.columns if c.startswith(f't{i}_') and c.endswith('_score')];P={str(c):[int(round(x)) if x==x else -1 for x in r] for c,r in zip(q.gp_code,q[sc].values)};print('PAI',len(P))
pickle.dump(dict(AC=AC,LS=LS,DS=DS,SG=SG,IN=IN,N=N,P=P,CNT=list(CNT),FLG=list(FLG)),open(B+'/out/s11agg.pkl','wb'))
f=lambda R:{k:round(100*R[k]/R.hh,1) for k in CNT}|{k:round(100*R['f'+k]/R.w,1) for k in FLG}|{'light x':round(R.l23/R.l12,2),'road by 2015 %':round(100*R.rn/R.vv,1)}
print('India',f(IN));C=pickle.load(open(B+'/out/agg.pkl','rb'));I=C[4];print('2011',{k:round(100*I[k]/I.rp,1) for k in('_tap','_awr','_pav','_bus','_mob','_net','_ban','_atm','_pow','_cld','_pds','_pos','_ang','_sub')});print(pd.DataFrame({s:f(SG.loc[s]) for s in SG.index if SG.hh[s]>0}).T[['wt','jd','lp','nt','rd','bb','bk','light x']].to_string())
