# merge the two printings of each Punjab district, link councils -> out/n_pb.pkl
import sys,re,pickle,collections,difflib,math,pandas as pd
from rapidfuzz import fuzz
B=sys.argv[1];sys.path.insert(0,B);import link;from link import kk
R=pickle.load(open(B+'/out/pb24.pkl','rb'));DM={'64061':'Shahid Bhagat Singh Nagar','64122':'Shahid Bhagat Singh Nagar','64124':'Sri Muktsar Sahib'};F=collections.Counter()
bad=re.compile(r'(?i)^(vacant|nil|no nomination.*|not elected|election.*|post.*)$')
def tid(s): 
  s=re.sub(r'(?i)\b(Slip|Un\W?opposed|Unanimous(ly)?|Elected|Sarpanch|Panch|Tr|Vill?age)\b','',s);s=re.sub(r'(\s+[A-Z][a-z]?)+$','',s) if len(s.split())>1 else s;return re.sub(r'\s+',' ',s).strip(' .-@/()')
G=collections.defaultdict(list)
for n,d,k,o in R:
  d=DM.get(n[-5:],d);q=[(b,tid(re.sub(r'^[A-Z][a-z]?\s','',g) if len(g)>6 else g),tid(re.sub(r'^([A-Z][a-z]?\s)+(?=[A-Z][a-z]{2})','',nm)),c,[[w if w.isdigit() else str(i+1),tid(x)] for i,(w,x) in enumerate(M)]) for _,b,g,nm,c,M in o];G[d].append(q)
  for b,g,nm,c,M in q:
    for t in nm.split()+[t for _,x in M for t in x.split()]: F[t]+=1
sc=lambda s:-99 if len(s)<3 else sum(math.log(1+F[t]) for t in s.split())/len(s.split())+(1 if 1<len(s.split())<4 else 0)
pick=lambda a,b:a if a==b else max((a,b),key=sc)
OUT=[];ag=dis=0
for d,D in G.items():
  D=sorted(D,key=lambda q:-sum(1 for x in q if x[1] and x[2]));A=D[0];C=D[1] if len(D)>1 else [];sm=difflib.SequenceMatcher(None,[kk(x[1]) or '?' for x in A],[kk(x[1]) or '!' for x in C],autojunk=False);mp={}
  for t,i1,i2,j1,j2 in sm.get_opcodes():
    if t=='equal' or t=='replace' and i2-i1==j2-j1:
      for i,j in zip(range(i1,i2),range(j1,j2)): mp[i]=j
  for i,x in enumerate(A):
    y=C[mp[i]] if i in mp else x;n=pick(x[2],y[2]);e=1 if x[2] and y[2] and fuzz.ratio(x[2],y[2])>80 else 0;ag+=e;dis+=(1-e) if i in mp and x[2] and y[2] else 0
    M=x[4];
    if len(y[4])==len(M): M=[[a[0] if a[0]==b[0] or int(a[0])==k+1 else b[0],pick(a[1],b[1])] for k,(a,b) in enumerate(zip(M,y[4]))]
    OUT.append((d,x[0] or y[0],pick(x[1],y[1]) if len(x[1])>2 else y[1],n,max(x[3],y[3]) if min(x[3],y[3])==0 else x[3],M))
print(len(OUT),'councils; both printings agree on',ag,'differ',dis,'no name',sum(1 for x in OUT if len(x[3])<3),'vacant',sum(1 for x in OUT if bad.match(x[3])))
print('one-word names',sum(1 for x in OUT if len(x[3].split())==1),'surname only',sum(1 for x in OUT if x[3] in('Singh','Kaur')));M=pd.read_pickle(B+'/out/w1.pkl');cat=pd.read_parquet(B+'/dl/in-rolls__lgd/data/release/lgd_gram_panchayats.parquet');L=link.Link(B,M,cat,'pb');res,rest,dm=L.run([(d,b,g) for d,b,g,*_ in OUT],80);print('linked',len(res),collections.Counter(h for _,h in res.values()),'left',len(rest),rest[::97][:25]);print(dm)
N={}
for d,b,g,n,c,W in OUT:
  z=res.get((d,b,g))
  if not z or z[0] in N: continue
  ok=len(n)>=3 and not bad.match(n);W=[[w,'' if bad.match(x) else x,0,''] for w,x in W]
  if ok or W: N[z[0]]=dict(h=[2024,n,0,0,0,0,0] if ok else 0,r=c,w=W,y=2024,close=z[1]=='close')
pickle.dump(N,open(B+'/out/n_pb.pkl','wb'));print('councils with data',len(N),'heads',sum(1 for v in N.values() if v['h']),'members',sum(len(v['w']) for v in N.values()),'of LGD councils',len(L.dt))
import random;random.seed(1);print(random.sample([(v['h'] and v['h'][1],v['r'],v['w'][:3]) for v in N.values()],8))
