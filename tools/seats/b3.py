# step 3: plausibility check of census profile against electors c.2011; repair metro seats; reconcile to state totals
import collections,pickle,sys,json,numpy as np,pandas as pd,importlib.util
from multiprocessing import Pool
B=sys.argv[1];D=B+'/dl/'
sp=importlib.util.spec_from_file_location('b2','../tools/seats/b2.py');b2=importlib.util.module_from_spec(sp);sys.modules['b2']=b2;sp.loader.exec_module(b2)
S,seats=pickle.load(open(B+'/out/s2.pkl','rb'))
tot={x['s']:x['pop'] for x in json.load(open(b2.DV+'states.json'))}
c=['State_Name','Year','Constituency_No','DelimID','Poll_No','Position','Electors','Valid_Votes']
t=pd.concat([pd.read_csv(D+f,usecols=c,low_memory=False) for f in('tcpd__tcpd-ld-data-archive/downloads/All_States/All_States_AE.csv.gz','in-rolls__eci_results/data/release/AE_2023_2026.csv.gz')])
t=t[(t.Position==1)&(t.Poll_No==0)&(t.Electors>0)]
if __name__=='__main__':
  with Pool() as p: E=dict(p.map(b2.est,sorted(S),chunksize=1))
  tb=0;dev=[];odd=[];q0=pd.read_csv(B+'/out/dist2011.csv');DP=dict(zip(q0['District code'].astype(int),q0['Population']))
  for st in sorted(S):
    X=[x for x in seats if x['st']==st];x0=t[t.State_Name==S[st].replace(' ','_')]
    x0=x0[x0.Year>=2024] if st in('as','jk') else x0[(x0.DelimID==4)]
    # AP 2009 results are numbered for undivided AP
    if st=='ap': x0=x0[x0.Year>=2019]
    x0=x0.assign(d=(x0.Year-2011).abs()).sort_values('d').drop_duplicates('Constituency_No')
    el=dict(zip(x0.Constituency_No.astype(int),x0.Electors))
    e=np.array([el.get(x['no'],np.nan) for x in X],float);d=np.array([np.nan if x.get('est') else x['cen']['pop'] for x in X],float);z=np.array([q['pop'] for q in E[st]],float)
    d[d==0]=np.nan
    ref=d if np.isfinite(d).sum()>len(X)/2 else z
    imp=e*np.nanmedian(ref/e)
    flag=set();city=collections.Counter()
    for i,x in enumerate(X):
      if E[st][i]['urb']>=60 or (x['cen'] and x['cen']['urb']>=60): city[x['dist'][2]]+=1
    ok=lambda v,i:np.isfinite(v) and (not np.isfinite(imp[i]) or .65<v/imp[i]<1.5)
    for i,x in enumerate(X):
      if x['name'].upper().startswith('SANGHA'): x['cen']=None;x.pop('est',None);continue
      u=E[st][i]['urb']>=60 or (x['cen'] and x['cen']['urb']>=60)
      if st in('as','jk','dl') or not ok(d[i],i) or (u and city[x['dist'][2]]>1): flag.add(i)
      else: x.pop('est',None)
    base=imp.copy()
    if st in('as','jk'): base=np.array([z[i] if ok(z[i],i) else imp[i] for i in range(len(X))])
    base=np.where(np.isfinite(base),base,z);how=collections.Counter()
    G=collections.defaultdict(list)
    for i,x in enumerate(X):
      if x['cen']: G[0 if st in('as','jk','dl') else x['dist'][2]].append(i)
    for g,v in G.items():
      f=[i for i in v if i in flag];dr=sum(d[i] for i in v if i not in flag);P=tot[S[st]] if g==0 else DP.get(g)
      if not f:
        if P and len(v)>2: dev.append((dr/P,X[v[0]]['dist'][0],len(v)))
        continue
      r=(P-dr)/base[f].sum() if P else np.nan
      good=np.isfinite(r) and .6<r<1.6
      how['district total' if good else 'electors only']+=len(f)
      if not good: odd.append((st,X[v[0]]['dist'][0],round(r,2),len(f),len(v)))
      for i in f:
        X[i]['cen']=dict(E[st][i]);X[i]['cen']['pop']=int(round(base[i]*(r if good else 1)));X[i]['est']=1 if good else 2
    s=sum(x['cen']['pop'] for x in X if x['cen']);tb+=len(flag)
    print(st,len(X),'est',len(flag),dict(how),'sum/official %.4f'%(s/tot[S[st]]))
  dv=np.array([q[0] for q in dev]);print('districts all-direct',len(dv),'within 5%%: %.2f within 10%%: %.2f'%(np.mean(abs(dv-1)<.05),np.mean(abs(dv-1)<.1)),sorted(dev)[:6],sorted(dev)[-6:]);print('odd',odd)
  print('total est',tb);pp=sorted([x for x in seats if x['cen']],key=lambda x:x['cen']['pop'])
  print([(x['st'],x['name'],x['cen']['pop'],x.get('est')) for x in pp[:10]+pp[-14:]])
  for dn in ('Mumbai','Mumbai Suburban','Bangalore','Hyderabad','Chennai','Kolkata','Ahmadabad','Surat','Pune','Lucknow','Moradabad','Visakhapatnam','Jaipur'):
    q=[x for x in seats if x['cen'] and x['dist'][0].strip()==dn];print(dn,len(q),round(sum(x['cen']['pop'] for x in q)/1e5,2),'lakh',sorted(x['cen']['pop'] for x in q)[::max(1,len(q)-1)])
  pickle.dump((S,seats),open(B+'/out/s3.pkl','wb'))
