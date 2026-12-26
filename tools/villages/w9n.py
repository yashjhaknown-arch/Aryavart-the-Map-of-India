# final district files: compact binary geometry + census columns + newest council data -> out/w9/<slug>.gz, out/didx9.pkl
import sys,json,gzip,pickle,os,re,collections,numpy as np,pandas as pd,struct,time,shapely
from multiprocessing import Pool
B=sys.argv[1];only=sys.argv[2].split(',') if len(sys.argv)>2 else None;sys.argv=['','',''];sys.path.insert(0,B);from w5c import vi
CC='p tp hh f m6 f6 sc st ml fl wm wf mw cl al hi p01 area sown irr fo pw km tn'.split()
PT={'CPI(M)':'CPM','AITC':'AITC','Independent':'IND','AIFB':'AIFB'}
CITY={'803162':'Bengaluru (BBMP)','802918':'Hyderabad (GHMC)','802947':'Visakhapatnam (GVMC)','800441':'Delhi (Municipal Corporation)','800442':'New Delhi (NDMC)','802813':'Pune Cantonment','800952':'Lucknow Cantonment','800867':'Bareilly Cantonment'}
def clean(n): return re.sub(r'\s*\((ct|m|np|na|cb|og|part|m corp|n\.?p\.?|tp|mc|nac|m\.?c\.?i?|gp|ina|its|eo|st|r|cmc)\)\s*$','',re.sub(r'\s*\(\s*(ct|og)\s*\)\s*','',n,flags=re.I),flags=re.I).strip() or n
def load():
  global K,D,KL,WB,NEW,UPT,EG
  K=pickle.load(open(B+'/out/key13.pkl','rb'));D=pd.read_pickle(B+'/out/cen.pkl');KL=pickle.load(open(B+'/out/klw.pkl','rb'));NEW=pickle.load(open(B+'/out/new.pkl','rb')) if os.path.exists(B+'/out/new.pkl') else {};UPT=pickle.load(open(B+'/out/upt.pkl','rb')) if os.path.exists(B+'/out/upt.pkl') else {}
  EG=pickle.load(open(B+'/out/eg.pkl','rb'))
  w,res=pickle.load(open(B+'/out/wb18.pkl','rb'));WB=collections.defaultdict(list);cap=lambda s:' '.join(q[:1].upper()+q[1:].lower() for q in re.sub('[^ -~]','',str(s)).split())
  for q in w.itertuples():
    c=res.get((q.zp_name,q.ps_name,q.gp_name))
    if c: 
      solo=q.solo;z=q.votes if q.votes>0 else -1 if solo else 0;p=PT.get(q.party,q.party if len(q.party)<9 else 'Others');no=re.sub(r'^.*?/','',q.ward);WB[c[0]].append([no,cap(q.cand_name),int(z),'',p] if z or solo else [no,'',0,'',''])
from rapidfuzz import fuzz as fz
nz=lambda s:re.sub('[^a-z]','',str(s).lower())
def enc(g,arcs):  # geometry structure
  if not g.get('type'): return [0],[]
  P=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']];s=[len(P)];r=[]
  for p in P:
    s.append(len(p))
    for q in p: s.append(len(q));r+=q
  return s,r
def rings(g):
  o=[]
  for p in shapely.get_parts(g):
    for r in [p.exterior,*p.interiors]:
      q=np.round(np.asarray(r.coords)*1e5).astype(int);q=q[np.r_[True,(np.diff(q,axis=0)!=0).any(1)]]
      if len(q)>3: o.append(np.vstack([q[:1],np.diff(q,axis=0)]).ravel().tolist())
  return o
def one(s):
  t=json.loads(gzip.decompress(open(f'{B}/out/w13/{s}.gz','rb').read()));V=t['objects']['v']['geometries'];d=t['d'];tv,gc=K[s];G=d['g'];st=d['s'];C=D.reindex(tv);src=collections.Counter()
  for g in V: g['properties']['n']=clean(g['properties']['n'])
  for g,q in zip(V,tv):
    if q in CITY: g['properties']['n']=CITY[q]
  # ---- politics
  for i,c in enumerate(gc):
    g=G[i]
    if st=='kl' and c!='0' and c in KL['g'] and KL['g'][c][2]:
      n,W,_=KL['g'][c]
      if g[0]=='Unnamed': g[0]=n
      G[i]=g=g[:7]+[0,[[str(w[0]),w[2],w[4],w[1],w[3]] for w in W],2025]
    if st=='wb' and c in WB: G[i]=g=g[:7]+[0,sorted(WB[c],key=lambda w:[int(x) if x.isdigit() else x for x in re.split(r'(\d+)',w[0])]),2018]
    if c in NEW and c not in('0','nan',''):
      z=NEW[c];g[3]=z.get('r',g[3]);g[4]=z['h'] or g[4];g[5]=z.get('p',g[5]);g[6]=80 if z.get('close') else 100
      if z.get('w'): G[i]=g=g[:7]+[0,z['w'],z['h'][0] if z['h'] else z['y']]
    g[1]=0
    # who the ministry's list names as head today: [name or 0 when the same as the result, woman?, source]
    e=EG.get(str(c)) if c not in('0','nan','') else None
    if e and fz.ratio(nz(e[4]),nz(g[0]))>=55:
      was=(g[4] or g[5] or [0,''])[1];g+=[0]*(10-len(g));has=bool(g[8])
      if e[2] and (not has or st=='wb'): g[8]=[[a,n,0,''] for a,n in e[2]];g[9]=0
      if e[0]: g.append([0 if was and fz.token_set_ratio(str(was).lower(),e[0].lower())>=75 else e[0],e[1],e[3]]);src['now']+=1
  WL=[dict(w) for w in d['w']]
  if st=='kl':
    ds={'thiruvananthapuram':'Thiruvanathapuram'}.get(s[3:],d['n']);at={v:i for i,v in enumerate(tv)}
    for i,c in enumerate(gc):
      if c!='0' and c in KL['g']: n,W,h=KL['g'][c];WL.append(dict(g=i,n=n,y=2025 if h else 0,W=[w[:5]+[rings(w[5])] for w in W]))
    for a,n,W,h,vs,_ in KL['x']:
      if a!=ds: continue
      i=len(G);G.append([n,0,0,-1,0,0,100,0,[[str(w[0]),w[2],w[4],w[1],w[3]] for w in W] if h else [],2025]);WL.append(dict(g=i,n=n,y=2025 if h else 0,W=[w[:5]+[rings(w[5])] for w in W]))
      for q in vs:
        if q in at and (V[at[q]]['properties'].get('g') is None or not (len(G[V[at[q]]['properties']['g']])>8 and G[V[at[q]]['properties']['g']][8])): V[at[q]]['properties']['g']=i
    tw=[(i,re.sub('[^a-z]','',g['properties']['n'].lower())) for i,g in enumerate(V) if g['properties'].get('t')]
    from rapidfuzz import fuzz
    for a,n,W,h in KL['t']:
      if a!=ds: continue
      z=max(((fuzz.ratio(re.sub('[^a-z]','',n.lower()),m),i) for i,m in tw),default=(0,None));WL.append(dict(t=z[1] if z[0]>=80 else -1,n=n,y=2025 if h else 0,W=[w[:5]+[rings(w[5])] for w in W]))
  if st=='up':
    for u in d['u']: u['w']=[];u['m']=0;u['c']=UPT.get((u.pop('from',d['n']),u['n']),0)
  # ---- census columns
  tn=C.nearest_town_name.where(C.nearest_town_name.notna()&(C.nearest_town_km>0)&(C.nearest_town_km<400));tn=[' '.join(q[:1].upper()+q[1:].lower() for q in x.split()) if isinstance(x,str) and x.isascii() else '' for x in tn];TN=['']+sorted(set(tn)-{''});ti={x:i for i,x in enumerate(TN)}
  lead={};grp=[];isl=np.ones(len(tv),bool)
  for i,x in enumerate(C.grp):
    if isinstance(x,str): lead.setdefault(x,[]).append(i)
  for x,L in lead.items():
    if len(L)>1: grp.append(L);isl[L[1:]]=False
    else: grp.append(L)
  kn=C.tp.notna().values;col={}
  for c in CC:
    if c=='p':  # population+1; 0 = not known
      q=np.where(C.kp.notna(),C.kp,np.where((C['pop']==0)|((C['pop']<20000)&(C.census_area_ha>0)),C['pop'],-1));a=np.nan_to_num(q,nan=-1).astype(int)+1
    elif c=='tp': a=np.where(isl&kn,np.nan_to_num(C.tp.values)-np.nan_to_num(C.kp.values),0)
    elif c=='tn': a=np.array([ti[x] for x in tn])
    elif c=='km': a=np.array([k if x else 0 for x,k in zip(tn,np.nan_to_num(C.nearest_town_km.values))])
    elif c=='area': a=np.nan_to_num(C.area.values)
    else: a=np.where(isl,np.nan_to_num(C[c].values),0);a=a+(1 if c=='p01' else 0)*(isl&C.p01.notna().values)
    col[c]=np.round(a).astype(np.int64)
  FL=[c for c in D.columns if c[0]=='_'];bits=np.array([np.where(isl,np.nan_to_num(C[c].values),0) for c in FL]).astype(np.uint8)
  # town history and facilities
  hist={}
  for i,(q,h) in enumerate(zip(tv,C['hist'])):
    if q>='800000' and isinstance(h,list) and sum(1 for x in h if x)>1: hist[i]=h
  fac={i:[int(x) if x==x else -1 for x in r] for i,(q,r) in enumerate(zip(tv,C[['t_hos','t_bed','t_ban','t_flu']].values)) if q>='800000' and (r==r).any()}
  # a town result belongs to the largest place of that name in the district
  tn_={}
  for i,g in enumerate(V):
    if g['properties'].get('t'): tn_.setdefault(re.sub('[^a-z]','',g['properties']['n'].lower()),[]).append(i)
  for u in d['u']:
    c=tn_.get(re.sub('[^a-z]','',V[u['t']]['properties']['n'].lower()),[]) if u.get('t') is not None else []
    if len(c)>1:
      b=max(c,key=lambda i:col['p'][i])
      if b!=u['t'] and not any(q.get('t')==b for q in d['u']): print('moved',s,u['n'],col['p'][u['t']],'->',col['p'][b]);u['t']=b
  # ---- write
  A=t['arcs'];n=[len(a) for a in A];P=np.vstack([np.array(a) for a in A]);h=np.zeros(len(P),bool);h[np.cumsum([0]+n[:-1])]=1;s0=np.diff(P[h],axis=0,prepend=[[0,0]]);S=[];R=[]
  for g in V: a,b=enc(g,A);S+=a;R+=b
  wr=[];wn=[]
  for w in WL:
    for x in w['W']: wn.append(len(x[5]));[wn.append(len(r)//2) for r in x[5]];wr+=[np.array(r).reshape(-1,2) for r in x[5]]
    w['W']=[[*x[:5]] for x in w['W']]
  wp=np.vstack(wr) if wr else np.zeros((0,2),int);wh=np.zeros(len(wp),bool)
  if wr: wh[np.cumsum([0]+[len(r) for r in wr[:-1]])]=1
  w0=np.diff(wp[wh],axis=0,prepend=[[0,0]]) if wr else wp
  st_=[n,s0[:,0],s0[:,1],P[~h,0],P[~h,1],S,np.diff(R,prepend=0),wn,w0[:,0],w0[:,1],wp[~wh,0],wp[~wh,1]]+[col[c] for c in CC]
  pr=[g['properties'] for g in V];d['w']=WL;d.update(tn=TN,grp=grp,hist=hist,fac=fac);J=dict(sc=t['transform']['scale'],tr=t['transform']['translate'],n=len(V),L=[len(x) for x in st_],N=[p['n'] for p in pr],T=[i for i,p in enumerate(pr) if p.get('t')],G=[p.get('g',-1) for p in pr],nf=len(FL),d=d)
  j=json.dumps(J,separators=(',',':'),ensure_ascii=False,allow_nan=False);assert j.isascii(),(s,re.findall('[^\x00-\x7f]+',j)[:3]);j=j.encode();b=b''.join(vi(x) for x in st_)+np.packbits(bits,axis=1).tobytes();z=gzip.compress(struct.pack('<I',len(j))+j+b,9,mtime=0);open(f'{B}/out/w9n/{s}.gz','wb').write(z)
  # ---- index entry
  e=[g[4] for g in G if g[4]];M=[100*(q[2]-q[5])/(q[2]+q[5]) for q in e if q[2] and q[5]];hh=sum(1 for g in G if g[4] or g[5] or len(g)>10);ex=sum(1 for g in G if g[4] or g[5]);wo=[g[10][1] for g in G if len(g)>10 and g[10][1]>=0];wl=[g[9] for g in G if len(g)>8 and g[8]];yy=[q[0] for q in e] or [g[5][0] for g in G if g[5]] or [y for y in wl if y]
  vil=[i for i,p in enumerate(pr) if not p.get('t')];pp=[col['p'][i]-1 for i in vil if col['p'][i]>1];r=dict(n=d['n'],v=len(vil),g=len(G),r=hh,w=len(wl),u=len(d['u']),c=len(WL),y=collections.Counter(yy).most_common(1)[0][0] if yy else 0)
  r['e']=ex
  if len(wo)>=10: r['wh']=round(100*sum(wo)/len(wo),1)
  if len(M)>=15: r['am']=round(sum(M)/len(M),1)
  if pp: r['av']=round(sum(pp)/len(pp))
  return s,r,len(z)
if __name__=='__main__':
  T=time.time();os.makedirs(B+'/out/w9n',exist_ok=True);load();X=pickle.load(open(B+'/out/didx13.pkl','rb')) if only and os.path.exists(B+'/out/didx13.pkl') else {}
  S=[s for s in K if not only or s in only or s[:2] in only];S.sort(key=lambda s:-len(K[s][0]))
  with Pool(4) as p:
    for s,r,z in p.imap_unordered(one,S,chunksize=2): X[s]=r;r['z']=z
  pickle.dump(X,open(B+'/out/didx13.pkl','wb'));print(len(S),'districts',sum(X[s]['z'] for s in S)/1e6,'MB; before',sum(os.path.getsize(f'{B}/out/w13/{s}.gz') for s in S)/1e6,round(time.time()-T))
