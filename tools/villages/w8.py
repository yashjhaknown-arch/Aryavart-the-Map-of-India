# Kerala 2025 and West Bengal 2018 council members -> out/w8.pkl {code:{st,w:[[no,name,votes,ward,party]],wy}}
import sys,pandas as pd,pickle,glob,re,collections
B=sys.argv[1];sys.path.insert(0,B);import ro,v1,link
R=ro.Ro();R.D=pickle.load(open(B+'/out/rod.pkl','rb'));R.dev=v1.rom
M=pd.read_pickle(B+'/out/w1.pkl');cat=pd.read_parquet(B+'/dl/in-rolls__lgd/data/release/lgd_gram_panchayats.parquet');OUT={}
T=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in re.sub(r'\s+',' ',str(s)).strip().split())
d=pd.read_csv(B+'/dl2/kl/trend_detailed_results_2025.csv',dtype=str);d['v']=pd.to_numeric(d.Votes,errors='coerce').fillna(0).astype(int);print('kl names',d[d.LB_Type=='Grama Panchayat'].Candidate_Name.head(6).tolist())
print(d[d.LB_Type=='Grama Panchayat'].groupby('District').LB_Code.nunique().to_dict())
g=d[d.LB_Type=='Grama Panchayat'].sort_values('v',ascending=False);w=g.drop_duplicates(['LB_Code','Ward_No']);t=g.groupby(['LB_Code','Ward_No']).v.apply(lambda s:len(s)>1 and s.iloc[0]==s.iloc[1]);print('ties',int(t.sum()))
L=link.Link(B,M,cat,'kl');U=[(a,'',b) for a,b in zip(w.District,w.LB_Name)];res,rest,dm=L.run(U);print('kl',len(set(U)),'linked',len(res),collections.Counter(h for _,h in res.values()),dm,rest[:30])
pickle.dump((w,res),open(B+'/out/kl25.pkl','wb'))
x=pd.read_excel(glob.glob(B+'/dl2/nkd98*/WB*')[0]);x.columns=[c.strip() for c in x.columns]
for c in('zp_name','ps_name','gp_name','ward','party','cand_name'): x[c]=x[c].astype(str).str.strip()
n=x.groupby(['zp_name','ps_name','gp_name','ward']).votes.transform('size');x['solo']=n==1;w=x.sort_values('votes',ascending=False).drop_duplicates(['zp_name','ps_name','gp_name','ward'])
print('wb winners',w.party.value_counts().head(8).to_dict(),'solo zero votes',int(((w.votes==0)&w.solo).sum()),'contested zero',int(((w.votes==0)&~w.solo).sum()))
L=link.Link(B,M,cat,'wb');U=[(a,b,c) for a,b,c in zip(w.zp_name,w.ps_name,w.gp_name)];res,rest,dm=L.run(U);print('wb',len(set(U)),'linked',len(res),collections.Counter(h for _,h in res.values()),dm,len(rest),rest[:20])
pickle.dump((w,res),open(B+'/out/wb18.pkl','wb'))
