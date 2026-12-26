# does the council placed on each UP/Bihar village agree with the independent code bridge?
import sys,json,gzip,pickle,pandas as pd,re,collections
from rapidfuzz import fuzz
B=sys.argv[1];D=B+'/dl/';b=pd.read_parquet(D+'in-rolls__lgd/data/release/election_lgd_bridge.parquet');b=b[(b.is_accepted.astype(str)=='True')&(b.year.astype(int)==2021)]
sys.path.insert(0,B);import ro,v1
M=pd.read_pickle(B+'/out/w1.pkl');vill=pd.read_pickle(B+'/out/vill.pkl')
for st,f,fn in(('up','uttar_pradesh','v1up'),('br','bihar','v2')):
  d=pd.read_parquet(D+f'in-rolls__local_elections/data/master/master_{f}.parquet',columns=['row_id','tier','year','winner','votes','gram_panchayat_latin']);d=d[(d.tier=='gp_head')&(d.year==2021)&d.winner.notna()].merge(b[['row_id','lgd_gp_code','link_method']],on='row_id');br={str(c).split('.')[0]:(ro.n(w),m,g) for c,w,m,g in zip(d.lgd_gp_code,d.winner,d.link_method,d.gram_panchayat_latin)}
  mine={};at={}
  if st=='up':
    G,W=pickle.load(open(B+'/out/v1a.pkl','rb'));R=pickle.load(open(B+'/out/v1up.pkl','rb'))
  else: W,R,_=pickle.load(open(B+'/out/v2.pkl','rb'))
  for k,rr in R.items():
    for i,l in rr.items():
      x=W[k][i];w=x['w'][0] if st=='up' and x['w'] else x['r21']['w'] if st=='br' and x.get('r21') else None
      if w: at[str(l[0]).split('.')[0]]=(st,k[1],i)
      if w: mine[str(l[0]).split('.')[0]]=(ro.n(w),l[1])
  both=[c for c in mine if c in br];ok=[c for c in both if fuzz.ratio(mine[c][0],br[c][0])>=88];print(st,'mine',len(mine),'bridge',len(br),'both',len(both),'same winner',round(len(ok)/len(both),4),'bridge only',len([c for c in br if c not in mine]))
  s=set(ok);t=collections.Counter((br[c][1],c in s) for c in both);print(dict(t));DB=globals().setdefault('DB',set());DB|={at[c] for c in both if c not in s};pickle.dump(DB,open(B+'/out/doubt.pkl','wb'));print([(mine[c],br[c]) for c in both if c not in s][:5])
