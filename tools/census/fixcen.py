# census.json: the census's own totals for India, the states and the unchanged districts; growth 2001-2011 only where it can be proved
import sys,pickle,numpy as np,pandas as pd,collections as C,json
B='./';sys.path.insert(0,B);import pk
c=pk.load(B+'au/cen_a.json');OLD=pk.load(B+'bak14b/data/census.json')['v'];I={k:i for i,k in enumerate(c['i'])};V=c['v']
P=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id');g=lambda n:P['pc11_pca_'+n]
F=pd.DataFrame(dict(p=g('tot_p'),hh=g('no_hh'),f=g('tot_f'),m6=g('m_06'),f6=g('f_06'),sc=g('p_sc'),st=g('p_st'),ml=g('m_lit'),fl=g('f_lit'),wm=g('tot_work_m'),wf=g('tot_work_f'),mw=g('mainwork_p'),cl=g('main_cl_p')+g('marg_cl_p'),al=g('main_al_p')+g('marg_al_p'),hi=g('main_hh_p')+g('marg_hh_p'))).astype(float);F['s']=P.pc11_state_id
# seven districts are short in that table: the census's own district totals (tables A-1, C-01 and the abstract) fill them
R=pd.read_parquet(B+'shrug/pca.parquet');pre=[x for x in R.columns if x.endswith('tot_p')][0][:-5];rw=lambda q,n:q[pre+n].fillna(0).sum()
def row(q):return dict(p=rw(q,'tot_p'),hh=rw(q,'no_hh'),f=rw(q,'tot_f'),m6=rw(q,'m_06'),f6=rw(q,'f_06'),sc=rw(q,'p_sc'),st=rw(q,'p_st'),ml=rw(q,'m_lit'),fl=rw(q,'f_lit'),wm=rw(q,'tot_work_m'),wf=rw(q,'tot_work_f'),mw=rw(q,'mainwork_p'),cl=rw(q,'main_cl_p')+rw(q,'marg_cl_p'),al=rw(q,'main_al_p')+rw(q,'marg_al_p'),hi=rw(q,'main_hh_p')+rw(q,'marg_hh_p'))
K='p hh f m6 f6 sc st ml fl wm wf mw cl al hi'.split()
CS_=pd.read_csv(B+'dl17/nishusharma1608_India-Census-2011-Analysis_master_india-districts-census-2011.csv').set_index('District code')
for k_,c_ in dict(p='Population',f='Female',sc='SC',st='ST',ml='Male_Literate',fl='Female_Literate',wm='Male_Workers',wf='Female_Workers',mw='Main_Workers',cl='Cultivator_Workers',al='Agricultural_Workers',hi='Household_Workers').items():
    for q_ in(332,334,337,343,344,345,381):F.loc[q_,k_]=CS_[c_][q_]
for q_,h_,m_,f_ in((332,846991,312340,296700),(334,817899,None,None),(337,2348683,489824,468149),(343,1781221,None,None),(344,1301610,349031,335981),(345,1114170,301989,285665),(381,579170,142037,129779)):
    F.loc[q_,'hh']=h_
    if m_:F.loc[q_,'m6']=m_;F.loc[q_,'f6']=f_
print('all districts',F.p.sum(),'West Bengal',F[F.s==19].p.sum(),F[F.s==19][['hh','m6','f6']].sum().tolist())
CODE=dict(zip([1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,19],'jk hp pb ch uk hr dl rj up br sk ar nl mn mz tr ml as jh od cg mp gj dn dn mh ap ka ga ld kl tn py an wb'.split()))
S=F.groupby(F.s.map(CODE))[K].sum();lad=F.loc[[3,4],K].sum();S.loc['la']=lad;S.loc['jk']-=lad
S.loc['od','p']=41974218;S.loc['od','sc']=7188463;S.loc['od','st']=9590756
# Telangana: ten old districts without the 294 villages of Khammam that went back to Andhra Pradesh in 2014. Bhadrachalam town stayed
key=pickle.load(open(B+'out/key13.pkl','rb'));kh=R[R.shrid2.str[6:9]=='541'].copy();kh['tv']=kh.shrid2.str[-6:];ap={v for s,(tv,_) in key.items() if s[:2]=='ap' for v in tv}-{'579086'};mv=kh[kh.tv.isin(ap)];M=pd.Series(row(mv));print('villages now in AP',len(mv),M.p)
ts=F.loc[list(range(532,542)),K].sum()-M;S.loc['ts']=ts;S.loc['ap']-=ts;print('TS',S.p['ts'],'AP',S.p['ap'],'all',S.p.sum());assert abs(S.p.sum()-1210854977)<1 and S.p['ts']==35003674 and S.p['ap']==49577103,(S.p.sum()-1210854977,S.p['ts'])
def put(id,r):
    i=I[id]
    for k in K:V[k][i]=int(round(r[k]))
for s in S.index:put('s-'+s,S.loc[s])
put('in',S.sum())
one,m=pickle.load(open(B+'au/one.pkl','rb'));MUM=m.pop('mh-mumbai')
for d,q in m.items():put('d-'+d,F.loc[q])
put('d-mh-mumbai',F.loc[[518,519],K].sum())
# people in towns with their own council can not be more than everyone
# ---- growth
U,T1,S1=pickle.load(open(B+'au/p01.pkl','rb'))
off=dict(up=20.2,br=25.4,mh=16.0,wb=13.8,mp=20.3,rj=21.3,tn=15.6,gj=19.3,ka=15.6,od=14.0,jh=22.4,ts=13.58,kl=4.9,pb=13.89,cg=22.6,hr=19.9,dl=21.2,uk=18.8,hp=12.9,tr=14.8,ml=27.9,mn=24.5,nl=-.6,ga=8.2,ar=26.0,py=28.1,mz=23.5,ch=17.2,sk=12.9,dn=54.995,an=6.9,ld=6.3,ap=9.21,la=17.8)
off['as']=17.1;off['in']=17.7
def gro(id,p0):i=I[id];V['p1'][i]=V['p'][i];V['p0'][i]=int(round(p0))
for s,x in off.items():gro('in' if s=='in' else 's-'+s,V['p'][I['in' if s=='in' else 's-'+s]]/(1+x/100))
# Jammu and Kashmir without Ladakh: both 2001 figures are known
i=I['s-jk'];jk01=S1['01'] if '01' in S1 else None;print('JK 2001',jk01,'whole growth',100*(12541302/jk01-1) if jk01 else None)
la01=V['p0'][I['s-la']];gro('s-jk',12541302/1.236-la01);print('JK',100*(V['p'][i]/V['p0'][i]-1),'LA',la01)
# growth is given only where a second source states the same figure (au/g6.py): 2001 people matched place by place, and the growth printed for the district
keep,GQ=pickle.load(open(B+'au/g6.pkl','rb'));_,_,out3=pickle.load(open(B+'au/g3.pkl','rb'));inv={q:d for d,(t,s,w,c_,q) in out3.items()}
print('districts of 2011 whose places can be trusted',C.Counter(GQ.values()))
AC,X,TT,FL=pickle.load(open(B+'out12/ac_m.pkl','rb'));X=X[~X.index.duplicated()]
Rq=pd.read_parquet(B+'shrug/pca.parquet',columns=['shrid2']);Dq=pd.Series(Rq.shrid2.str[6:9].astype(int).values,index=Rq.shrid2.str[-6:].values);Dq=Dq[~Dq.index.duplicated()].reindex(X.index)
X['ok']=[GQ.get(int(q),False) if q==q else False for q in Dq];o=X[(X.p>20000)&(X.p0>0)&(X.p1>5*X.p0)];X.loc[o.index,'ok']=False;print('places with a broken 2001 match',len(o))
W=pickle.load(open(B+'out/key13.pkl','rb'));SS=C.defaultdict(lambda:[0.,0.,0.,0.])   # id -> people, people in trusted places with a 2001 figure, their 2001 figure
def add(id,q,w):
    r=SS[id];x=XX.get(q)
    if x is None:return
    p,p0,p1,ok=x;r[0]+=p*w
    if ok:
        r[3]+=p*w
        if p0>0 and p1>0:r[1]+=p1*w;r[2]+=p0*w
XX={q:(p,p0,p1,k) for q,p,p0,p1,k in zip(X.index,X.p,X.p0,X.p1,X.ok)}
t=json.load(open('./site/data/seats.json')) if False else None
LSO={}   # assembly seat -> Lok Sabha seat, from the packed file
import pickle as _p
LSO=_p.load(open(B+'au/ac2ls.pkl','rb'))
for q,i_,w in zip(TT.q,TT.i,TT.w):
    add(i_,q,w)
    if i_ in LSO:add(LSO[i_],q,w)
for s,(tv,_) in W.items():
    for v in tv:add('d-'+s,v,1)
n=C.Counter()
for id,i in I.items():
    if id[:2]=='s-' or id=='in':continue
    if id[:2]=='d-' and id[2:] in keep:gro(id,V['p'][i]/(1+keep[id[2:]]/100));n['proved district']+=1;continue
    if id=='d-dn-dadra-and-nagar-haveli':gro(id,220490);n['known']+=1;continue
    r=SS.get(id) or [0,0,0,0];V['p0'][i]=V['p1'][i]=0
    if id[:2]=='d-' and id[2:] in inv.values():n['district not proved']+=1;continue
    if not r[0]:n['no places']+=1;continue
    if r[3]<.97*r[0]:n['in a district that is not proved']+=1;continue
    if r[1]<.93*r[0]:n['too few places with 2001']+=1;continue
    g_=r[1]/r[2]
    if not .7<=g_<=1.8:n['not believable']+=1;continue
    gro(id,V['p'][i]/g_);n['sum']+=1
print(n)
gr=lambda id:round(100*(V['p1'][I[id]]/V['p0'][I[id]]-1),1) if V['p0'][I[id]] else None
print({s:gr('s-'+s) for s in sorted(S.index)},gr('in'));A=[(id,gr(id)) for id in I if gr(id) is not None and abs(gr(id))>55];print('very high or low',len(A),A[:40])
# people in towns, 2011: the census's own state totals (Wikipedia's list quotes them); the sums of the towns agree within a fraction of a percent
import re
t=open(B+'dl15/List_of_states_and_union_territories_of_India_by_population.txt',encoding='utf8').read();t=re.sub(r'<ref.*?(?:</ref>|/>)','',t,flags=re.S);ST_={'Uttar Pradesh':'up','Bihar':'br','Maharashtra':'mh','West Bengal':'wb','Madhya Pradesh':'mp','Rajasthan':'rj','Tamil Nadu':'tn','Gujarat':'gj','Karnataka':'ka','Andhra Pradesh':'ap','Odisha':'od','Jharkhand':'jh','Telangana':'ts','Assam':'as','Kerala':'kl','Punjab':'pb','Chhattisgarh':'cg','Haryana':'hr','Delhi':'dl','Uttarakhand':'uk','Himachal Pradesh':'hp','Tripura':'tr','Meghalaya':'ml','Manipur':'mn','Nagaland':'nl','Goa':'ga','Arunachal Pradesh':'ar','Puducherry':'py','Mizoram':'mz','Chandigarh':'ch','Sikkim':'sk','Andaman and Nicobar Islands':'an','Lakshadweep':'ld'}
got={}
for r in t[t.find('Urban pop. (2011 Census)'):].split('\n|-')[1:]:
    nm=re.search(r'\[\[([^\]|(,]*)',r);n=[int(x.replace(',','')) for x in re.findall(r'(?<![\d.])(\d[\d,]{3,})(?![\d.])',r)]
    k=ST_.get(nm[1].strip()) if nm else None
    if k:
        p_=V['p'][I['s-'+k]];pr=[(a,b) for a in n for b in n if a+b in(p_,p_+1,p_-1)]
        if pr:u_=V['up'][I['s-'+k]];b=min((x for q in pr for x in q),key=lambda x:abs(x-u_));got[k]=(b,u_);V['up'][I['s-'+k]]=b
print('town people: official and ours differ by',{k:round(100*(b/a-1),2) for k,(a,b) in got.items() if abs(b/a-1)>.0005},'exactly the same',[k for k,(a,b) in got.items() if a==b],'not found',[k for k in ST_.values() if k not in got]);V['up'][I['in']]=377106125;V['nt'][I['in']]=7935;V['up'][I['s-mn']]=834154
W_=pickle.load(open(B+'au/twdir.pkl','rb'));d_=W_['d'];ct_=d_[d_.n.str.contains(r'\(\s*CT\b')&(d_.c!='317647')].groupby('s').c.nunique();tw_=d_[d_.c.isin(W_['tw'])].groupby('s').c.nunique()
CS='jk hp pb ch uk hr dl rj up br sk ar nl mn mz tr ml as wb jh od cg mp gj . . mh . ka ga ld kl tn py an'.split()
for q_,k_ in enumerate(CS):
    if k_!='.' and k_!='jk':
        c_=f'{q_+1:02d}';n_=int(ct_.get(c_,0)+tw_.get(c_,0));o_=V['nt'][I['s-'+k_]]
        if n_!=o_:print('towns',k_,o_,'->',n_)
        V['nt'][I['s-'+k_]]=n_
for id,i in I.items():
    if V['up'][i]>V['p'][i]:V['up'][i]=V['p'][i]
D=[(id,OLD['p'][i],V['p'][i],round(100*(OLD['p'][i]/V['p'][i]-1),2)) for id,i in I.items() if OLD['p'][i]!=V['p'][i]];print('people changed in',len(D),sorted(D,key=lambda x:-abs(x[3]))[:14])
pk.save(B+'au/census.json',c)
