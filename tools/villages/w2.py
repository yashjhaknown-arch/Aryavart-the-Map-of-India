# council results for states outside UP/Bihar, keyed by council code -> out/w2.pkl ; romaniser -> out/ro.pkl
import sys,pandas as pd,re,collections,pickle,time
from rapidfuzz import fuzz,process
T=time.time();B=sys.argv[1];sys.path.insert(0,B);import v1,ro
D=B+'/dl/';m=D+'in-rolls__local_elections/data/master/master_';R=ro.Ro();S={}
C=['row_id','tier','year','election_type','district','district_latin','block','block_latin','gram_panchayat','gram_panchayat_latin','ward_no','ward_name','body','winner','winner_latin','votes','runner_up','runner_up_votes','seat_candidates','reserved_label','unopposed']
for s in('uttar_pradesh','bihar','karnataka','telangana','haryana','tamil_nadu','kerala','rajasthan','jharkhand','uttarakhand'):
  d=pd.read_parquet(m+s+'.parquet',columns=C);S[s]=d
  for a in('winner','district','block','gram_panchayat'): R.learn(d[a],d[a+'_latin'])
WU=pickle.load(open(B+'/out/v1a.pkl','rb'))[1];e=[(x['w'][0],x['w'][1]) for L in WU.values() for x in L if x['w'] and isinstance(x['w'][1],str)];R.learn(*zip(*e),w=3);e=[(x['h'],x['be']) for L in WU.values() for x in L if x.get('be')];print('pairs',len(e));R.done(v1.rom);print('dictionary',len(R.D),time.time()-T)
od=pd.read_parquet(D+'in-rolls__local_elections_odisha/data/release/2022/sarpanch_winners.parquet');od=od[~od.winner_is_note.astype(bool)&od.winner.notna()].assign(tier='gp_head');od['row_id']=['o%d'%i for i in range(len(od))];S['odisha']=od
mh=pd.read_parquet(D+'in-rolls__local_elections_maharashtra/data/release/sarpanch_results.parquet');mh=mh[mh.winner.notna()].assign(tier='gp_head');mh['row_id']='m'+mh.seat_event_id.astype(str);mh['unopposed']=mh.unopposed_from_candidates;S['maharashtra']=mh
b=pd.read_parquet(D+'in-rolls__lgd/data/release/election_lgd_bridge.parquet');b=b[b.is_accepted.astype(str)=='True'];bm=dict(zip(b.row_id,b.lgd_gp_code.astype(str).str.split('.').str[0]))
M=pd.read_pickle(B+'/out/w1.pkl');cat=pd.read_parquet(D+'in-rolls__lgd/data/release/lgd_gram_panchayats.parquet')
k=lambda s:re.sub(r'(.)\1+',r'\1',re.sub('[^a-z]','',str(s).lower()).replace('ee','i').replace('oo','u').replace('w','v').replace('sh','s').replace('th','t').replace('dh','d').replace('bh','b').replace('ph','f').replace('kh','k').replace('gh','g').replace('ch','c').replace('aa','a').replace('zh','l'))
ST=dict(telangana='ts',haryana='hr',tamil_nadu='tn',kerala='kl',rajasthan='rj',jharkhand='jh',uttarakhand='uk',odisha='od',maharashtra='mh')
LS={'ts':'Telangana','hr':'Haryana','tn':'Tamil Nadu','kl':'Kerala','rj':'Rajasthan','jh':'Jharkhand','uk':'Uttarakhand','od':'Odisha','mh':'Maharashtra'}
RES=lambda s:-1 if not isinstance(s,str) or not s else ((4 if s.startswith('SC') else 6 if s.startswith('ST') else 2 if re.match('OBC|BC|MBC|EBC',s) else 0)+(1 if 'Woman' in s and 'Other than' not in s else 0))
iv=lambda v:0 if pd.isna(v) or v=='' else int(v)
OUT={};rep=[]
for s,st in ST.items():
  d=S[s];d=d[d.winner.notna()&(d.winner.astype(str).str.len()>1)].copy();d['year']=d.year.astype(int)
  d=d[d.year>=(2015 if s!='tamil_nadu' else 2011)]
  for a in('district','block','gram_panchayat'):
    d[a+'_e']=[y if isinstance(y,str) and y else R(x) for x,y in zip(d[a],d[a+'_latin'] if a+'_latin' in d else [None]*len(d))]
  if s=='kerala': d['gram_panchayat_e']=d.body.map(R)
  g=M[M.st==st];names=collections.defaultdict(set);blk={};dt={}
  for c in('gp','gp2'):
    for q,x,y,z,w in zip(g[c],g.gp_name,g.GP_NAME,g.block_name,g.dt):
      if q!='nan' and q!='None':
        for h in((x,) if c=='gp' else (y,)):
          if isinstance(h,str): names[q].add(k(h))
        dt.setdefault(q,w);blk.setdefault(q,k(z))
  for q,x,z in zip(cat.lgd_gp_code.astype(str),cat.gp_name,cat.block_name):
    if q in dt: names[q].add(k(x))
  ex=collections.defaultdict(list)
  for q,h in names.items():
    for x in h: ex[x].append(q)
  U=d.drop_duplicates(['year','district_e','block_e','gram_panchayat_e'] if s!='kerala' else ['year','district_e','gram_panchayat_e'])
  dv=collections.defaultdict(collections.Counter);bv=collections.defaultdict(collections.Counter)
  for a,bb,x in zip(U.district_e,U.block_e,U.gram_panchayat_e):
    h=ex.get(k(x),[])
    if 0<len(h)<=6:
      for q in h: dv[k(a)][dt[q]]+=1/len(h);bv[k(a)+k(bb)][blk[q]]+=1/len(h)
  dm={a:{z for z,v in c.items() if v>=.12*sum(c.values())} for a,c in dv.items()};bmx={a:c.most_common(1)[0][0] for a,c in bv.items()}
  res={};how=collections.Counter()
  for y,G in d[d.tier==('gp_ward' if s=='kerala' else 'gp_head')].drop_duplicates('row_id' if s!='kerala' else ['year','district_e','gram_panchayat_e']).groupby('year'):
    used=set();rest=[]
    for r in G.itertuples():
      q=bm.get(r.row_id)
      if q in dt and q not in used: used.add(q);res[(y,r.district_e,r.block_e if s!='kerala' else '',r.gram_panchayat_e)]=q;how[y,'code']+=1
      else: rest.append(r)
    for th in(100,86):
      left=[]
      for r in rest:
        ds=dm.get(k(r.district_e),set());x=k(r.gram_panchayat_e);bb=bmx.get(k(r.district_e)+k(r.block_e));best=None
        P=[q for q in ex.get(x,[])] if th==100 else None
        if P is None: P=[q for q in cand[tuple(sorted(ds))]] if tuple(sorted(ds)) in cand else cand.setdefault(tuple(sorted(ds)),[q for q in dt if dt[q] in ds])
        else: cand={}
        sc=[]
        for q in P:
          if q in used or dt[q] not in ds: continue
          f=100 if th==100 else max((fuzz.ratio(x,h) for h in names[q] if h),default=0)
          if f>=th: sc.append((f+(8 if blk[q]==bb else 0),q))
        sc.sort(reverse=True)
        if sc and (len(sc)==1 or sc[0][0]-sc[1][0]>=4): q=sc[0][1];used.add(q);res[(y,r.district_e,r.block_e if s!='kerala' else '',r.gram_panchayat_e)]=q;how[y,'name' if th==100 else 'fuzzy']+=1
        else: left.append(r)
      rest=left
    how[y,'none']+=len(rest)
  tcl=lambda r:R(r.winner) if not(hasattr(r,'winner_latin') and isinstance(r.winner_latin,str) and ro.na.search(str(r.winner))) else ' '.join(w[:1].upper()+w[1:] for w in r.winner_latin.replace('.',' ').split())
  for r in d.sort_values('year',ascending=False).itertuples():
    q=res.get((r.year,r.district_e,r.block_e if s!='kerala' else '',r.gram_panchayat_e))
    if not q or r.tier not in('gp_head','gp_ward'): continue
    o=OUT.setdefault(q,dict(st=st,h=[],w=None,wy=0))
    if r.tier=='gp_head':
      if len(o['h'])<2 and all(z[0]!=r.year for z in o['h']):
        nr=getattr(r,'reserved_label',None);o['h'].append([r.year,tcl(r),iv(getattr(r,'votes',0)),R(r.runner_up) if isinstance(getattr(r,'runner_up',None),str) else 0,iv(getattr(r,'runner_up_votes',0)),iv(getattr(r,'seat_candidates',0)),RES(nr),1 if str(getattr(r,'unopposed',''))=='True' else 0])
    else:
      if o['wy'] in(0,r.year): o['wy']=r.year;o['w']=o['w'] or [];o['w'].append([str(r.ward_no).split('.')[0].lstrip('0'),tcl(r),iv(r.votes),R(r.ward_name) if isinstance(r.ward_name,str) else ''])
  Z=[o for o in OUT.values() if o['st']==st];print(s,{f'{a} {b}':n for (a,b),n in sorted(how.items())},'councils',len(Z),'of',g.gp.nunique(),'ward lists',sum(1 for o in Z if o['w']),round(time.time()-T),flush=True)
for o in OUT.values():
  if o['w']: 
    u={x[0]:x for x in o['w']};o['w']=sorted(u.values(),key=lambda x:(int(re.match(r'\d+',x[0])[0]) if re.match(r'\d+',x[0]) else 999,x[0]))
print('dictionary hits',R.hit,'rule words',sum(R.miss.values()),R.miss.most_common(12));pickle.dump(OUT,open(B+'/out/w2.pkl','wb'));pickle.dump(R.D,open(B+'/out/rod.pkl','wb'))
import random;random.seed(4);print(*[random.choice([o for o in OUT.values() if o['st']==st]) for st in('tn','rj','uk','mh','kl')],sep='\n')
