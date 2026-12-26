# Goa 2022 (sarpanches, members) and Tripura 2024 (pradhans) -> out/n_ga.pkl, out/n_tr.pkl
import sys,re,glob,pickle,collections,pandas as pd,statistics as sx
B=sys.argv[1];sys.path.insert(0,B);from xr import *;import link
cl=lambda s:' '.join(w[:1].upper()+w[1:].lower() if len(w)>1 else w.upper() for w in re.sub(r'\s+',' ',re.sub(r'[^A-Za-z .\-]',' ',s)).replace('.',' ').split())
RM={x:i+1 for i,x in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII'.split())}
def res(s): z=re.sub('[^a-z]','',s.lower());b=4 if 'sc' in z else 6 if 'st' in z else 2 if 'obc' in z else 0;return b+(1 if 'wom' in z else 0)
def goa(n):
  O=[];tal='';dt='';cur=None;prev=None;on=False
  for W in pages(glob.glob(f'{B}/dl3/xml/gk/*{n}.SII*')[0]):
    R=rows(W);X=collections.Counter()
    for y,q in R:
      for a,c,s in cells(q): 
        if 780<a<1000: X[a//10]+=1
    mx=max(X.values()) if X else 0;xn=(min(x for x in X if X[x]+X[x+1]>=max(2,.35*mx))*10-15) if mx>1 else 800;prev=None
    for y,q in R:
      s=' '.join(w[4] for w in q)
      if y<350 and re.search('(?i)gazette|series',s): continue
      if re.search('(?i)taluka ?/ ?block',s): 
        m=re.search(r'(?i)block[^A-Za-z]*([A-Za-z]+)',s);tal=m[1] if m else '';m=re.search(r'(North|South)',s);dt=(m[1]+' Goa') if m else dt;on=True;cur=None;continue
      if re.search('(?i)director of panchayat|notification',s): on=False
      if not on or re.search('(?i)name of|^\W*(sr|no)\W|address',s): continue
      g=[w for w in q if w[0]<xn-5];ser=g and re.fullmatch(r'\W*\d{1,2}\W*',g[0][4]) and g[0][0]<430;gt=' '.join(w[4] for w in (g[1:] if ser else g));C=cells([w for w in q if w[0]>=xn-5]);nm=C[0][2] if C and C[0][0]<xn+190 else ''
      if ser and re.search('[A-Za-z]{3}',gt): cur=dict(d=dt,t=tal,g=gt,m=[],n='',c=0,un=0);O.append(cur);first=1
      elif cur and gt and re.search('[A-Za-z]{3}',gt) and len(gt)<40: cur['g']+=' '+gt
      if not cur: continue
      if n==21:
        if ser and gt: cur['n']=nm;prev=y
        elif prev and nm and y-prev<75: 
          if not re.match(r'(?i)^(h|r|near|opp|c)\b',nm) and not re.search(r',\s*$',cur['n']) and re.match(r'^[A-Z][a-z]+ ,',nm): cur['n']+=' '+nm.split(',')[0]
          prev=None
        if 'nopposed' in nm: cur['un']=1
      else:
        w=re.search(r'(?i)w[ao]rd\W*([IVXl1]+)\b',s)
        if w: 
          k=RM.get(w[1].upper().replace('1','I').replace('L','I'),len(cur['m'])+1);cur['m'].append([k,cl(re.split(' H ?\.| ,|,|R / o',nm)[0]),0]);last=cur['m'][-1]
        if cur['m'] and 'nopposed' in s: cur['m'][-1][2]=-1
  return O
S=goa(21);T=goa(20);print('goa sarpanch rows',len(S),'member councils',len(T),sum(len(x['m']) for x in T));print([(x['t'],x['g'],cl(x['n'])) for x in S[::17]],[(x['g'],x['m'][:3]) for x in T[::40]])
M=pd.read_pickle(B+'/out/w1.pkl');cat=pd.read_parquet(B+'/dl/in-rolls__lgd/data/release/lgd_gram_panchayats.parquet')
gn=lambda s:cl(re.sub(r'(?i)\b(village|panchayat|v ?p|lo|unopposed|suggestions?)\b','',s)).replace('- ','-').replace(' -','-')
L=link.Link(B,M,cat,'ga')
def run(L,U,fz): r,rest,dm=L.run(U,fz);return r,rest
N={}
for A,k in((S,'h'),(T,'w')):
  r,rest=run(L,[(x['d'],x['t'],gn(x['g'])) for x in A],72);print(k,'linked',len(r),'of',len(A),'left',[z[2] for z in rest][:40])
  for x in A:
    c=r.get((x['d'],x['t'],gn(x['g'])))
    if not c: continue
    z=N.setdefault(c[0],dict(h=0,w=[],y=2022,close=False));z['close']|=c[1]=='close'
    if k=='h' and len(cl(x['n']))>4: z['h']=[2022,cl(x['n']),0,0,0,0,x['un']]
    if k=='w': z['w']=[[str(a),b,v,''] for a,b,v in x['m']]
pickle.dump(N,open(B+'/out/n_ga.pkl','wb'));print('goa',len(N),sum(1 for v in N.values() if v['h']),sum(len(v['w']) for v in N.values()),'councils on map',len(L.dt))
# Tripura
DR={'Uttar':'North','Dakshin':'South','Purba':'East','Paschim':'West','Worth':'North'};dr=lambda s:' '.join(DR.get(w,w) for w in s.split())
O=[];blk=''
for f in glob.glob(B+'/dl3/xml/tk/*220241632*'):
  for W in pages(f):
    ws=[w for w in W if w[4] not in '|[]_']
    for y,q in rows(ws):
      s=' '.join(w[4] for w in q);m=re.search(r'(?i)name of block\W*([A-Za-z .\-]+)',s)
      if m: blk=cl(m[1]);continue
      if re.search('(?i)name of|gazette|panchayat$|rule|published',s) or y<260: continue
      C=cells([w for w in q if re.search('[A-Za-z]',w[4])],1.3);g=[c for c in C if 440<c[0]<860];p=[c for c in C if 930<c[0]<1200]
      if g and p: O.append((blk,dr(cl(re.sub(r'\bGP\b','',g[0][2]))),re.sub(r'^(Smt|Sri|Shri|Mrs|Sr|Smtt?)\s','',cl(p[0][2]))))
L=link.Link(B,M,cat,'tr');bd=collections.Counter();r,rest=run(L,[(a,a,b) for a,b,_ in O],80);print('tripura rows',len(O),'blocks',len({a for a,_,_ in O}),'linked',len(r),'of map',len(L.dt),[z[1:] for z in rest][:25])
N={}
for a,b,n in O:
  c=r.get((a,a,b))
  if c and len(n)>4: N[c[0]]=dict(h=[2024,n,0,0,0,0,0],w=[],y=2024,close=c[1]=='close')
pickle.dump(N,open(B+'/out/n_tr.pkl','wb'));print(len(N),[(v['h'][1]) for v in list(N.values())[::25]])
