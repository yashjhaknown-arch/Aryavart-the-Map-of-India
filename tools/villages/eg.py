# ministry list (eGramSwaraj, Oct 2026) + Karnataka portal -> out/eg.pkl {lgd code: (head, woman?, [[ward,name]..], src)}
import pandas as pd,re,json,pickle,collections,os
B='./';m=pd.read_parquet(B+'dl4/eg/data/members.parquet');g=pd.read_parquet(B+'dl4/eg/data/gps.parquet')
BAD=re.compile(r"^(na|nil+|abc\w*|a b c|test\w*|vacant|sarpanch|panch|member|ward member|name+|president|pradhan|mukhiya|mr|mrs|smt|no name|not available|dummy|xyz|blank|rikt|khali|none|null|\W*)$",re.I)
BAN=re.compile(r"prasha|prasas|administrat|vacant|sachiv|gram ?panchayat|\bpost\b|\bdist\b|\btal\b|\bgrampan|not elect|ward no|sarpanch|up ?sarp|\bmember\b|gramsevak|officer|rikt|khali|\btest",re.I)
def nm(s):
  if not isinstance(s,str): return ''
  s=re.sub(r'\s+',' ',re.sub(r'[^A-Za-z. ()/\'-]',' ',str(s or ''))).strip(' .-/()\'');s=re.sub(r'^(shri|shree|sri|smt|smti|shrimati|shriamati|shiramati|mrs|mr|miss|kumari|ku|dr|md)\.? +(?=\w)',lambda q:q[0] if q[1].lower() in('md','kumari','dr') else '',s,flags=re.I)
  l=re.sub('[^a-z]','',s.lower())
  if len(l)<3 or len(s)>46 or BAD.match(s) or BAN.search(s) or re.search(r'(.)\1\1',l) or not re.search('[aeiouy]',l): return ''
  return ' '.join('-'.join(w[:1].upper()+w[1:].lower() for w in q.split('-')) for q in s.split())
m['n']=[nm(x) for x in m.elected_name];gn=dict(zip(g.gp_code,g.gp_name));one=set(g.gp_code[g.heads_listed==1]);O={};c=collections.Counter()
h=m[(m.designation_class=='head')&m.gp_code.isin(one)];H={q:(n,int(x=='Female')) for q,n,x in zip(h.gp_code,h.n,h.gender) if n}
W=collections.defaultdict(list);skip={27,32,10,3,36}
m['ward_no']=m.ward_no.fillna(0).astype(int)
w=m[(m.designation_class=='ward_member')&~m.state_code.isin(skip)&(m.n!='')]
for q,n,a,b,s in zip(w.gp_code,w.n,w.ward_no,w.ward_name,w.state_code):
  x=str(a) if a else ''
  if s==19 and isinstance(b,str): r=re.search(r'(\d+)\s*$',b);x=r[1] if r else ''
  if s in(11,12) and isinstance(b,str): x=re.sub('[^ -~]','',b).strip()[:24]
  if [x,n] not in W[q]: W[q].append([x,n])
# lists that are only placeholders repeat one name
W={q:sorted(v,key=lambda t:(int(t[0]) if t[0].isdigit() else 999,t[0])) for q,v in W.items() if len({n for _,n in v})>=max(2,.6*len(v))}
for q in gn:
  if q in H or q in W: O[str(q)]=(*H.get(q,('',-1)),W.get(q,[]),'m',gn[q])
if os.path.exists(B+'dl4/ka.json'):
  for r in json.load(open(B+'dl4/ka.json')):
    if r.get('err') or not r.get('lgd'): continue
    P=[(nm(a),s) for a,d,s in r['M'] if d and re.match(r'adh|president',d.strip(),re.I) and nm(a)];M=[]
    for a,d,s in r['M']:
      if nm(a) and ['',nm(a)] not in M: M.append(['',nm(a)])
    c['ka members']+=bool(M);c['ka heads']+=len(P)==1
    if len(P)==1 or len(M)>3: O[str(r['lgd'])]=(P[0][0] if len(P)==1 else '',int(P[0][1]=='Female') if len(P)==1 else -1,M if len(M)>3 else [],'k',r['g'])
pickle.dump(O,open(B+'out/eg.pkl','wb'));print(len(O),'councils; heads',sum(1 for v in O.values() if v[0]),'members',sum(len(v[2]) for v in O.values()),dict(c));print('women heads',sum(v[1]==1 for v in O.values() if v[0]))
import random;random.seed(4);print(random.sample([v[0] for v in O.values() if v[0]],30));print(collections.Counter(v[0] for v in O.values() if v[0]).most_common(12))
