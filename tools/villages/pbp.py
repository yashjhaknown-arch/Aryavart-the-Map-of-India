# Punjab 2024 sarpanches from gazette text: a page counts only when its council, name and office columns line up
import sys,re,glob,html,collections,pickle,pandas as pd
from rapidfuzz import fuzz,process
B=sys.argv[1];sys.path.insert(0,B);from link import kk,k
M=pd.read_pickle(B+'/out/w1.pkl');M=M[M.st=='pb'];ds=sorted(M.dt.unique());GN=collections.defaultdict(lambda:collections.defaultdict(set))
for c,x,y,d in zip(M.gp,M.gp_name,M.GP_NAME,M.dt):
  for n in(x,y):
    if isinstance(n,str) and c not in('nan','None'): GN[d][k(n)].add(c)
OF=re.compile(r'^\W*(sarpanch|panch|s[ao]rp[ao]nch)\b',re.I);CAT=re.compile(r'^\W*(general|gen|sc|s\.c\.?|bc|b\.c\.?|women|woman|w|obc|sc\W*\(?w.*|gen\w*\W*\(?w.*|general women|sc women|bc\W*\(?w.*|male|female|unreserved|reserved|\(w\)|\(women\))\W*$',re.I)
AL={'shahidbhagatsinghnagar':'Shahid Bhagat Singh Nagar','nawanshahr':'Shahid Bhagat Singh Nagar','sasnagar':'Sahibzada Ajit Singh Nag*','sahibzadaajitsinghnagar':'Sahibzada Ajit Singh Nag*','mohali':'Sahibzada Ajit Singh Nag*','ropar':'Rupnagar','muktsar':'Sri Muktsar Sahib','ferozepur':'Firozpur'}
print(ds)
def dist(t):
  h=t[:9000];z=re.sub('[^a-z]','',h.lower())
  for a,b in AL.items():
    if a in z and b in ds: return b
  c=[(z.count(re.sub('[^a-z]','',d.lower())),d) for d in ds];c=[x for x in c if x[0]];return max(c)[1] if c else None
name=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in re.sub(r'[^A-Za-z .]','',s).replace('.',' ').split())
def page(L,G):
  gp=[];nm=[];of=[];inl=[];keys=list(G)
  for l in L:
    s=l.strip()
    if not s or re.search('GOVT|GAZ|SCHEDULE|ELECTED|OFFICE|Name of|^\W*\d*\W*$|BLOCK',s,re.I): continue
    m=re.match(r'^(?P<n>.*?[A-Za-z].*?)\s+(sarpanch)\W*(general|gen|sc|bc|women|\(|$|-)',s,re.I)
    if m: 
      q=name(re.sub(r'^\W*\d+','',m['n']));inl.append((len(of),q));of.append(1);nm.append(q);continue
    if re.search(r'[A-Za-z]{3,}.*\bpanch\b',s,re.I) and not OF.match(s): of.append(0);nm.append(name(re.split('panch',s,flags=re.I)[0]));continue
    if OF.match(s): of.append(1 if re.match(r'^\W*s',s,re.I) else 0);continue
    if CAT.match(s): continue
    q=re.sub(r'^\W*\d+\W*','',s);q=re.sub(r'\W*\d*\W*$','',q);u=k(q)
    if len(u)>2:
      r=process.extractOne(u,keys,scorer=fuzz.ratio,score_cutoff=88 if len(u)>5 else 95)
      per=re.search(r'\b(singh|kaur|kumar|devi|rani|lal|ram|chand|masih|kumari|begum|khan|sharma)\b',s,re.I) and not re.match(r'^\W*\d',s)
      if r and not per:
        if not gp or gp[-1]!=r[0]: gp.append(r[0])
        continue
    nm.append(name(q) or '?')
  return gp,nm,of
OUT=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));st=collections.Counter()
for f in sorted(glob.glob(B+'/dl3/gz/pb/*.txt')):
  t=html.unescape(open(f).read())
  if len(re.findall('sarpanch',t,re.I))<100: continue
  d=dist(t);P=re.split(r'(?=^.*GOVT\W*GAZ.*$)',t,flags=re.M);a=b=c=0
  for p in P:
    gp,nm,of=page(p.split('\n'),GN[d]);s=sum(of)
    if not s: continue
    a+=s
    if len(gp)==s: b+=s
    if len(nm)==len(of) and len(gp)==s:
      c+=s;W=[n for n,o in zip(nm,of) if o]
      for g,w in zip(gp,W): OUT[d][g][w]+=1
  st[d]+=c;print(f[-20:-4],d,len(GN[d]),'pages',len(P),'sarpanch rows',a,'councils line up',b,'all line up',c)
print({d:len(v) for d,v in OUT.items()},sum(len(v) for v in OUT.values()));pickle.dump({d:{g:dict(c) for g,c in v.items()} for d,v in OUT.items()},open(B+'/out/pb24.pkl','wb'))
