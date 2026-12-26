# big cities missing from the place-level census file: rebuilt as district total minus every other place in that district
import pandas as pd,numpy as np,sys
B=sys.argv[1];D=pd.read_pickle(B+'/out/cen_bak.pkl');d=pd.read_csv(B+'/shrug/pca11/pc11_pca_clean_pc11dist.csv');d.index=[f"{int(a):02d}-{int(b):03d}" for a,b in zip(d.pc11_state_id,d.pc11_district_id)]
V={'p':['tot_p'],'hh':['no_hh'],'f':['tot_f'],'m6':['m_06'],'f6':['f_06'],'sc':['p_sc'],'st':['p_st'],'ml':['m_lit'],'fl':['f_lit'],'wm':['tot_work_m'],'wf':['tot_work_f'],'mw':['mainwork_p'],'cl':['main_cl_p','marg_cl_p'],'al':['main_al_p','marg_al_p'],'hi':['main_hh_p','marg_hh_p']}
sh=np.where(D.grp.notna()&(D.tp>0),D.kp/D.tp,1.0);k=D.s.str[3:9]
def rest(x):
  m=(k==x).values;o={}
  for c,v in V.items(): o[c]=d.loc[x,['pc11_pca_'+z for z in v]].sum()-(D.kp[m] if c=='p' else D[c][m]*sh[m]).sum()
  return o
def put(q,o,add=None):
  for c,v in o.items():
    v=max(0,round(v+(add or {}).get(c,0)))
    if c=='p': D.loc[q,'kp']=v;D.loc[q,'tp']=v
    else: D.loc[q,c]=v
  D.loc[q,'grp']=None;D.loc[q,'p01']=np.nan;print(q,D.loc[q,['kp','hh','f','sc','ml','fl','wm','wf','cl']].tolist(),'lit',(D.ml[q]+D.fl[q])/(D.kp[q]-D.m6[q]-D.f6[q]))
rec=lambda q:{'p':D.tp[q],**{c:D[c][q] for c in V if c!='p'}}
h=rec('574216');a=rest('28-536');b=rest('28-544');v=rec('802947');print('GHMC pieces',h['p'],a['p'],D.loc['802918',['kp','tp','s','grp']].tolist(),'GVMC',b['p'],D.loc['802947',['kp','tp','s','grp']].tolist())
g=(D.grp==D.grp['802947'])&(D.index!='802947')&(D.index!='586073') if isinstance(D.grp['802947'],str) else None
h['p']-=12740;put('802918',a,h);w=rec('586073');put('802947',b,{x:v[x]+w[x] for x in V})
for q,p in(('574216',12740),('586073',np.nan)):
  if q in D.index:
    D.loc[q,'kp']=p;D.loc[q,[c for c in V if c!='p']+['tp','p01']]=np.nan;D.loc[q,'grp']=None
for q in('802998',):
  D.loc[q,'kp']=np.nan;D.loc[q,[c for c in V if c!='p']+['tp','p01']]=np.nan;D.loc[q,'grp']=None
print(D[(D.s.str[3:9].isin(['28-551','28-535']))&(D.index>='800000')].sort_values('kp')[['kp','tp','s']].tail(8));print({x:rest(x)['p'] for x in('28-551','28-535')});D.to_pickle(B+'/out/cen.pkl');print(D.kp.sum()/1e6)
