# district files, all India: out/w/<slug>.json.gz + out/didx2.json + out/vall2.geojsonl  (usage: w4.py scratch site [only])
import sys,json,re,os,collections,shapely,pandas as pd,numpy as np,subprocess,time,gzip,pickle,unicodedata as U
from shapely.geometry import mapping,shape
from scipy.spatial import cKDTree
from multiprocessing import Pool
B,O=sys.argv[1:3];only=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None;T=time.time();sys.path.insert(0,B);import ro,v1
R=ro.Ro();R.D=pickle.load(open(B+'/out/rod.pkl','rb'));R.dev=v1.rom
FIX={'Sri Potti Sriramulu Nell*':'Sri Potti Sriramulu Nellore','Anantpur':'Anantapur','Sri Sathya sai':'Sri Sathya Sai','North  & Middle Andaman':'North and Middle Andaman','Bametara':'Bemetara','Balrampur':'Balrampur','Janjgir - Champa':'Janjgir-Champa','Kabeerdham':'Kabirdham','Dakshin Bastar Dantewada':'Dantewada','Uttar Bastar Kanker':'Kanker','Ahmadabad':'Ahmedabad','Banas Kantha':'Banaskantha','Sabar Kantha':'Sabarkantha','Panch Mahals':'Panchmahal','Chota Udaipur':'Chhota Udepur','Dohad':'Dahod','The Dangs':'Dangs','Kachchh':'Kutch','Mahesana':'Mehsana','Lahul & Spiti':'Lahaul and Spiti','Badgam':'Budgam','Shupiyan':'Shopian','Punch':'Poonch','Bandipore':'Bandipora','Kodarma':'Koderma','Pashchimi Singhbhum':'West Singhbhum','Purbi Singhbhum':'East Singhbhum','Sahibganj':'Sahibganj','Saraikela-kharsawan':'Seraikela Kharsawan','Bagalkote':'Bagalkot','Bangalore':'Bengaluru Urban','East Nimar':'Khandwa (East Nimar)','West Nimar':'Khargone (West Nimar)','Hoshangabad':'Narmadapuram (Hoshangabad)','Ahmadnagar':'Ahilyanagar (Ahmednagar)','Aurangabad':'Chhatrapati Sambhajinagar (Aurangabad)','Bid':'Beed','Buldana':'Buldhana','Gondiya':'Gondia','Osmanabad':'Dharashiv (Osmanabad)','Ribhoi':'Ri Bhoi','Saiha':'Siaha','Anugul':'Angul','Baleshwar':'Balasore','Baudh':'Boudh','Debagarh':'Deogarh','Jajapur':'Jajpur','Kendujhar':'Kendujhar','Subarnapur':'Subarnapur','Nabarangapur':'Nabarangpur','Sahibzada Ajit Singh Nag*':'Sahibzada Ajit Singh Nagar (Mohali)','Chittaurgarh':'Chittorgarh','Dhaulpur':'Dholpur','Ganganagar':'Sri Ganganagar','Jalor':'Jalore','Jhunjhunun':'Jhunjhunu','East District':'Gangtok (East)','North  District':'Mangan (North)','South District':'Namchi (South)','West District':'Gyalshing (West)','KAnchipuram':'Kancheepuram','Kallakurichchi':'Kallakurichi','Tiruppattur':'Tirupathur','Jangoan':'Jangaon','Jayashankar':'Jayashankar Bhupalpally','Kumuram Bheem Asifabad':'Kumuram Bheem Asifabad','Warangal Rural':'Warangal','Warangal Urban':'Hanumakonda','Sipahijala':'Sepahijala','Garhwal':'Pauri Garhwal','Hardwar':'Haridwar','Darjiling':'Darjeeling','Maldah':'Malda','Medinipur West':'Paschim Medinipur','North Twenty Four Pargan*':'North 24 Parganas','South Twenty Four Pargana':'South 24 Parganas','Puruliya':'Purulia','Hooghly':'Hooghly','Gurugram':'Gurugram','Y.S.R.':'YSR Kadapa','Konaseema':'Dr. B.R. Ambedkar Konaseema','Karimganj':'Sribhumi (Karimganj)','Nicobars':'Nicobar','Dadra & Nagar Haveli':'Dadra and Nagar Haveli','Raigarh|mh':'Raigad','Unokoti':'Unakoti','Upper Dibang Valley':'Dibang Valley','Ramanagara':'Ramanagara (Bengaluru South)','Alipurduar':'Alipurduar'}
SHN={'Faizabad':'Ayodhya','Kheri':'Lakhimpur Kheri','Mahrajganj':'Maharajganj','Shrawasti':'Shravasti','Bara Banki':'Barabanki','Kaimur (bhabua)':'Kaimur','Pashchim Champaran':'West Champaran','Purba Champaran':'East Champaran'};DB=pickle.load(open(B+'/out/doubt.pkl','rb'))
asc=lambda s:''.join(c for c in U.normalize('NFKD',str(s)) if ord(c)<128)
def tt(s):
  s=re.sub(r'\s+',' ',asc(s)).strip(' .,-');s=re.sub(r'\(\s*',' (',s);s=re.sub(r'\s+',' ',s)
  return re.sub(r"[A-Za-z][A-Za-z']*",lambda m:m[0][:1].upper()+m[0][1:].lower(),s)
def top(s): c=collections.Counter(x for x in s if isinstance(x,str) and x.strip());return c.most_common(1)[0][0] if c else ''
PTY=lambda p:p or ''
def dd(rings):
  o=[]
  for r in rings:
    q=np.round(np.asarray(r)*1e5).astype(int);q=q[np.r_[True,(np.diff(q,axis=0)!=0).any(1)]]
    if len(q)>3: o.append(np.vstack([q[:1],np.diff(q,axis=0)]).ravel().tolist())
  return o
def wards(z,win,ti):
  best={}
  for no,n,g in z['L']:
    no=None if no is None or no!=no else int(no)
    k=no if no is not None else ('x',len(best))
    if k not in best or g.area>best[k][2].area: best[k]=(no,n,g)
  y,V=win if win else (0,{});L=[]
  for k,(no,n,g) in sorted(best.items(),key=lambda x:(isinstance(x[0],tuple),x[0])):
    s=shapely.simplify(g,6e-5);P=[p for p in getattr(s,'geoms',[s]) if p.geom_type=='Polygon'];v=V.get(no) or ['','',0]
    L.append([no or 0,n,v[0],PTY(v[1]),v[2],dd([r.coords for p in P for r in [p.exterior,*p.interiors]])])
  return dict(t=ti,n=tt(z['n']),y=y,W=L)
def topo(slug,fc):
  p=f'{B}/out/w/{slug}.geojson';o=p[:-8]+'.topo.json';json.dump(fc,open(p,'w'))
  subprocess.run([B+'/node/node_modules/.bin/mapshaper','-i',p,'name=v','snap','-clean','overlap-rule=min-area','sliver-control=0','gap-fill-area=0.02km2','allow-empty','-simplify','weighted','keep-shapes','17%','-o',o,'format=topojson','quantization=16000'],capture_output=True,text=True)
  t=json.load(open(o));os.remove(p);os.remove(o);return t
def save(slug,t,extra):
  D=t['d'];G=D['g'];pr=[g['properties'] for g in t['objects']['v']['geometries']];e=[g[4] for g in G if g[4]]
  M=[100*(q[2]-q[5])/(q[2]+q[5]) for q in e if q[2] and q[5]];pp=[q['p'] for q in pr if q.get('p') and not q.get('t')]
  s=json.dumps(t,separators=(',',':'),ensure_ascii=False,allow_nan=False);bad=re.findall(r'[^\x00-\x7f]+',s);z=gzip.compress(s.encode(),7,mtime=0);open(f'{B}/out/w/{slug}.gz','wb').write(z)
  y=collections.Counter(q[0] for q in e).most_common(1)[0][0] if e else (collections.Counter(g[5][0] for g in G if g[5]).most_common(1)[0][0] if any(g[5] for g in G) else (collections.Counter(g[9] for g in G if len(g)>9 and g[9]).most_common(1) or [[0]])[0][0])
  h=sum(1 for g in G if g[4] or g[5]);wl=sum(1 for g in G if len(g)>8 and g[8]);r=dict(n=D['n'],v=sum(1 for q in pr if not q.get('t')),g=len(G),r=h,w=wl,u=len(D['u']),c=len(D['w']),y=y,**extra)
  if len(M)>=15: r['am']=round(sum(M)/len(M),1)
  if pp: r['av']=round(sum(pp)/len(pp))
  return slug,r,len(z),collections.Counter(bad).most_common(3),sum(1 for g in t['objects']['v']['geometries'] if not g.get('type'))
def new(a):
  slug,st,dn,g=a
  if g.tv.duplicated().any():
    m=g[g.tv.duplicated(keep=False)].groupby('tv').g.agg(lambda q:shapely.union_all(shapely.make_valid(q.values)));g=g.drop_duplicates('tv').copy();g['g']=[m.get(t,x) for t,x in zip(g.tv,g.g)]
  F=[];gx={};gl=[];blk={};N=collections.defaultdict(lambda:[[],[]]);tw={}
  for q in g.itertuples():
    t=q.tv>='800000'
    if not t:
      c=q.gp if q.gp not in('nan','None') else None
      if c and c not in W and q.gp2 in W: c=q.gp2
      if c: N[c][0].append(q.gp_name if isinstance(q.gp_name,str) else q.GP_NAME);N[c][1].append(q.block_name if isinstance(q.block_name,str) else q.sdtname)
  bl=sorted({tt(top(b)) for _,b in N.values()});bi={b:i for i,b in enumerate(bl)}
  for c,(n,b) in sorted(N.items(),key=lambda x:tt(top(x[1][0]))):
    o=W.get(c);h=o['h'] if o else [];f=lambda e:[e[0],asc(e[1]),e[2],0,asc(e[3]) if e[3] else 0,e[4],e[5] or (1 if e[7] else 0)]
    gx[c]=len(gl);cur=h[0] if h else None;row=[tt(top(n)) or 'Unnamed',0,bi[tt(top(b))],cur[6] if cur else -1,f(cur) if cur else 0,f(h[1])[:4] if len(h)>1 else 0,100]
    if o and o['w']: row+=[0,sorted([[x[0].translate(ro.DG).lstrip('0'),asc(x[1]),x[2],tt(x[3])] for x in o['w']],key=lambda x:int(re.sub('[^0-9]','',x[0]) or 999)),o['wy']]
    gl.append(row)
  WL=[]
  for q in g.itertuples():
    t=q.tv>='800000';pr=dict(n=tt(q.vilname if isinstance(q.vilname,str) and re.search('[A-Za-z]',q.vilname) else q.tv_name) or 'Unnamed')
    if t: pr['t']=1
    if q.t_pop2011==q.t_pop2011 and q.t_pop2011>0: pr['p']=int(q.t_pop2011)
    if not t:
      c=q.gp if q.gp in gx else q.gp2
      if q.gp not in W and q.gp2 in W: c=q.gp2
      if c in gx: pr['g']=gx[c]
    if q.tv in CW: WL.append(wards(CW[q.tv],WIN.get(q.tv),len(F)))
    F.append(dict(type='Feature',properties=pr,geometry=mapping(q.g)))
  t=topo(slug,dict(type='FeatureCollection',features=F));t['d']=dict(n=dn,s=st,b=bl,g=gl,u=[],o=[],w=WL);return save(slug,t,{})
def old(a):
  slug,f=a;t=json.load(open(f'{O}/v/{f}.json'));D=t['d'];V=t['objects']['v']['geometries'];s=t['transform']['scale'];tr=t['transform']['translate'];A=[np.cumsum(np.array(q),0)*s+tr for q in t['arcs']]
  def ce(g):
    P=[r for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]) for r in p[:1]] if g.get('type') else []
    P=[np.vstack([A[i] if i>=0 else A[~i][::-1] for i in r]) for r in P];return max(P,key=len).mean(0) if P else (0,0)
  xy=np.array([ce(g) for g in V]);S=UB[UB.st==D['s']].reset_index(drop=True);_,ix=cKDTree(np.c_[S.x,S.y]).query(xy);bn=collections.defaultdict(collections.Counter);tvs=S.tv.values[ix]
  for g,i in zip(V,ix):
    k=g['properties'].get('g')
    g['properties']['n']=tt(g['properties']['n'])
    if k is not None and isinstance(S.block_name[i],str): bn[D['g'][k][2]][S.block_name[i]]+=1
  bl=[tt(bn[i].most_common(1)[0][0]) if bn[i] else R(b) for i,b in enumerate(D['b'])];ob={ro.n(b):x for b,x in zip(D['b'],bl)}
  e7=lambda e:[e[0],R(e[7]) if len(e)>7 and isinstance(e[7],str) else R(e[1]),e[2],e[3],R(e[4]) if e[4] else 0,e[5],e[6]]
  bad={i for a,d,i in DB if a==D['s'] and SHN.get(d,d)==D['n']}
  for gi,g in enumerate(D['g']):
    if gi in bad: g[6]=min(g[6] or 80,80)
    g[0]=tt(g[0]);g[1]=0
    if g[4]: g[4]=e7(g[4])
    if g[5]: g[5]=[g[5][0],R(g[5][1]),g[5][2],g[5][3]]
    if len(g)>7:
      if g[7]: g[7]=e7(g[7])
      if len(g)>8 and g[8]: g[8]=[[w[0],R(w[1]),w[2] or (-1 if w[6]==1 else 0),''] for w in g[8]];g.append(2021)
  D['b']=bl;D['n']=tt(D['n']) if D['n']!='Kushinagar' else D['n']
  for u in D['u']:
    u.pop('h',None);u['n']=R(u['n']) if ro.na.search(u['n']) else u['n']
    if u['m']: u['m']=[R(x) if isinstance(x,str) and i in(1,5) else x for i,x in enumerate(u['m'])]
    u['w']=[[R(re.sub(r'^\s*(\d+)[\s.\-]*',r'\1 ',w[0])),R(w[1]),w[2],w[3]] for w in u['w']]
  D['o']=[[o[0],ob.get(ro.n(o[1])) or R(o[1]),o[2],R(o[3]) if o[3] else 0,o[4]] for o in D['o']]
  D['w']=[wards(CW[x],WIN.get(x),i) for i,x in enumerate(tvs) if x in CW and V[i]['properties'].get('t')]
  return save(slug,t,{})
def run(a): return (new if len(a)==4 else old)(a)
if __name__=='__main__':
  M=pd.read_pickle(B+'/out/w1.pkl');W=pickle.load(open(B+'/out/w2.pkl','rb'));CW,GW=pickle.load(open(B+'/out/w3.pkl','rb'));WIN={}
  for (b,y),v in GW.items():
    c={'Greater Mumbai':'802794','Chennai':'803339','Coimbatore':'803984','Kolkata':'801742','Chandigarh':'800286','Bhubaneswar Municipal Corporation':'801859','Bhopal':'802312','Delhi':'800441'}.get(b)
    if c: WIN[c]=(y,v)
  UB=M[M.st.isin(['up','br'])][['st','tv','x','y','block_name']];os.makedirs(B+'/out/w',exist_ok=True)
  L=json.load(open(O+'/data/local.json'));J=[(g['properties']['i'][2:],g['properties']['f']) for g in L['objects']['d']['geometries']];used={j[0] for j in J};tag=[]
  for (st,dt),g in M[~M.st.isin(['up','br'])].groupby(['st','dt']):
    dn=FIX.get(f'{dt}|{st}') or FIX.get(dt,dt);dn=dn if st!='cg' or dt!='Raigarh' else 'Raigarh'
    if dt=='Aurangabad' and st!='mh': dn=dt
    slug=st+'-'+re.sub('[^a-z]+','-',re.sub(r'\(.*','',dn).lower()).strip('-')
    assert slug not in used,slug
    used.add(slug);J.append((slug,st,dn,g[['tv','tv_name','vilname','t_pop2011','gp','gp2','gp_name','GP_NAME','block_name','sdtname','g']]));tag.append((slug,g.index))
  if only: J=[j for j in J if j[0] in only or 'old' in only and len(j)==2]
  J.sort(key=lambda j:-(len(j[3]) if len(j)==4 else 3000));print(len(J),'districts',time.time()-T,flush=True);X=pickle.load(open(B+'/out/didx2.pkl','rb')) if only and os.path.exists(B+'/out/didx2.pkl') else {};bad=[];emp=0
  with Pool(4) as p:
    for i,(s,r,z,b,e) in enumerate(p.imap_unordered(run,J,chunksize=1)):
      X[s]={**r,'z':z};bad+=b;emp+=e
      if i%100==0: print(i,s,z,round(time.time()-T),flush=True)
  pickle.dump(X,open(B+'/out/didx2.pkl','wb'));print('DONE',len(X),'MB',sum(x['z'] for x in X.values())/1e6,'non-ASCII left',bad[:12],'empty',emp,time.time()-T)
  pickle.dump(tag,open(B+'/out/tag.pkl','wb'))
