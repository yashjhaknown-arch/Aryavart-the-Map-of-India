# people, literacy, work and jobs of 1991-2013 added up on today's districts, assembly seats and Lok Sabha seats -> hist.pkl
import zipfile,pandas as pd,numpy as np,pickle,json,collections
B='work/';R='./'
def rd(z,p,cols,sep=''):
    zf=zipfile.ZipFile(f'src/shrug/{z}.zip');d=pd.read_csv(zf.open(next(n for n in zf.namelist() if n.endswith('_shrid.csv'))),usecols=['shrid2']+[p+c for c in cols.values()]).set_index('shrid2');d.columns=[{p+v:k for k,v in cols.items()}[c] for c in d.columns];return d.astype('float64')
base=dict(p='tot_p',f='tot_f',k='p_06',kf='f_06',sc='p_sc',st='p_st',l='p_lit',lf='f_lit')
a91=rd('pca91','pc91_pca_',{**base,'w':'mainwork_p','mf':'mainwork_f','gf':'margwork_f','cl':'main_cl_p','al':'main_al_p'})
a01=rd('pca01','pc01_pca_',{**base,'w':'mainwork_p','wf':'tot_work_f','cl':'main_cl_p','al':'main_al_p'})
a11=pd.read_parquet(B+'shrug/pca.parquet');print(list(a11.columns)[:6],a11.index.name)
a11=a11.reset_index().set_index('shrid2') if 'shrid2' in a11.reset_index() else a11
def pick(c):
    for x in('pc11_pca_'+c,c):
        if x in a11:return a11[x].astype('float64')
    return None
m={**base,'w':'mainwork_p','wf':'tot_work_f','cl':'main_cl_p','al':'main_al_p'};a11=pd.DataFrame({k:pick(v) for k,v in m.items() if pick(v) is not None});print('2011 has',list(a11.columns))
E={y:rd('ec'+z,f'ec{z}_',dict(j='emp_all',jf='emp_f',jm='emp_manuf',jg='emp_gov')) for y,z in((1990,'90'),(1998,'98'),(2005,'05'),(2013,'13'))}
zf=zipfile.ZipFile('src/shrug/secc-cons-rural.zip');s1=pd.read_csv(zf.open('secc_cons_rural_shrid.csv'),usecols=['shrid2','secc_cons_pc_rural','secc_pov_rate_rural']).set_index('shrid2')
for n,d in(('91',a91),('01',a01),('11',a11)):print(n,len(d),round(d.p.sum()/1e6,1),'M')
for y,d in E.items():print(y,len(d),round(d.j.sum()/1e6,1),'M jobs')
a91['wf']=a91.mf+a91.gf;a91=a91.drop(columns=['mf','gf'])
pickle.dump((a91,a01,a11,E,s1),open('hraw.pkl','wb'))
