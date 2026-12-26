# Punjab 2024: sarpanch and panches from word positions -> out/pb24.pkl [(district,block,council,name,res,[[ward,name]])]
import sys,re,glob,collections,pickle,os,pandas as pd,statistics as sx
from multiprocessing import Pool
B=sys.argv[1];sys.path.insert(0,B);from xr import *
NM=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in re.sub(r'(?<=[a-z])(?=[A-Z])',' ',re.sub(r'[^A-Za-z .()@/]','',s).replace('.',' ')).split())
JO=re.compile(r'(?i)(?<=[a-z]{3})(singh|kaur|kumar|devi|rani)\b')
def cat(s):
  z=re.sub('[^a-z]','',s.lower());w=('w' in z.replace('scw','w') and 'w' in z);sc=z[:2]=='sc';bc=z[:2] in('bc','ob')
  return (4 if sc else 2 if bc else 0)+(1 if w else 0) if z else 0
HD=[('Shahid Bhagat Singh Nagar','shahidbhagat|nawan'),('Sahibzada Ajit Singh Nag*','sahibzada|sasnagar|mohali'),('Sri Muktsar Sahib','muktsar'),('Fatehgarh Sahib','fatehgarhsahib|fatehghar'),('Firozpur','ferozepur|firozpur'),('Tarn Taran','tarntaran'),('Malerkotla','malerkotla')]+[(d,d.lower()) for d in 'Amritsar Barnala Bathinda Faridkot Fazilka Gurdaspur Hoshiarpur Jalandhar Kapurthala Ludhiana Mansa Moga Pathankot Patiala Rupnagar Sangrur'.split()]
def doc(f):
  P=list(pages(f));t=' '.join(w[4] for p in P[:2] for w in p);m=re.search(r'(?i)distr?ict\W+(?:of\W+)?([A-Za-z ]{4,30})|([A-Za-z]+)\W+district\b',t);z=re.sub('[^a-z]','',t.lower());ds=None
  for h in ([m[1] or m[2]] if m else [])+[t]:
    y=re.sub('[^a-z]','',h.lower());c=[(y.find(re.search(p,y)[0]),d) for d,p in HD if re.search(p,y)]
    if c: ds=min(c)[1];break
  O=[];blk='';cur=None
  for W in P:
    R=rows(W);of=[]
    for y,q in R:
      o=next((w for w in q if re.match(r'(?i)^\W*(sarpanch|panch)',w[4])),None);of.append(o)
    L=collections.Counter()
    for (y,q),o in zip(R,of):
      if o:
        for a,c,t in cells(q,.8):
          if c<o[0]+5 and re.match(r'[A-Za-z]',t) and len(re.sub('[^A-Za-z]','',t))>2: L[round(a/10)]+=1
    n=sum(1 for o in of if o)
    if not n: 
      for y,q in R:
        s=' '.join(w[4] for w in q);b=re.match(r'(?i)^\W*(?:name of )?block\W*(.{3,30})$',s)
        if b and not re.search('(?i)panchayat|schedule',s): blk=NM(b[1])
      continue
    S={x:L[x]+L[x+1]+L[x-1] for x in L};top=[x for x in S if S[x]>=.4*n];ox=sx.median([o[0] for o in of if o and not re.match(r'(?i)\W*sar',o[4])] or [o[0] for o in of if o])
    if not top: nx=max(S,key=S.get) if S else None
    else:
      # columns whose starts line up; the name column is the last one before the office column
      g=[];[g.append([x]) if not g or x-g[-1][-1]>2 else g[-1].append(x) for x in sorted(top)];nx=max(g[-1],key=lambda x:L[x])
    if nx is None: continue
    nx=nx*10-18;ys=[y for (y,q),o in zip(R,of) if o];pit=sx.median([b-a for a,b in zip(ys,ys[1:])]) if len(ys)>2 else 80;last=None
    for (y,q),o in zip(R,of):
      s=' '.join(w[4] for w in q);b=re.match(r'(?i)^\W*(?:name of )?block\W*(.{3,30})$',s)
      if b and not o: blk=NM(b[1]);continue
      if re.search('(?i)GOVT|GAZ\\.|EXTRA',s) or (not o and re.search('(?i)serial|sr\\b|category|schedule|office|name of|panchayat',s)): last=None;continue
      nm=[w[4] for w in q if w[0]>=nx and (not o or w[2]<=o[0]+5) and w[0]<ox-15 and re.search('[A-Za-z]',w[4])];gp=[w for w in q if w[0]<nx and w[2]<nx+30 and re.match(r'[A-Za-z(]',w[4])]
      if not o:
        if last and y-last[0]<.86*pit:
          if nm: last[1]['n' if last[2] else 'w'].append(nm) if last[2] else last[1]['m'][-1].__setitem__(1,last[1]['m'][-1][1]+' '+' '.join(nm)) if last[1]['m'] else 0
          if last[2] and gp: last[1]['g'].append(' '.join(w[4] for w in gp if len(re.sub('[^A-Za-z]','',w[4]))>1))
        continue
      sar=bool(re.match(r'(?i)^\W*sar',o[4]));aft=[w for w in q if w[0]>o[0]+5]
      if sar:
        cur=dict(d=ds,b=blk,g=[' '.join(w[4] for w in gp if len(re.sub('[^A-Za-z]','',w[4]))>1 or w[0]<nx-200)],n=[nm],c=cat(' '.join(w[4] for w in aft)),m=[]);O.append(cur)
      elif cur:
        a=o[4]+' '+' '.join(w[4] for w in aft);k=re.search(r'(?i)(?:no\.?\s*[.,:]?\s*|panch\W*(?:w\w*\W*)*)(\d{1,2})\b',a);cur['m'].append([k[1] if k else '',' '.join(nm)])
      last=(y,cur,sar) if cur else None
  o=[]
  for c in O:
    nm=NM(' '.join(x for l in c['n'] for x in l));nm=JO.sub(r' \1',nm) if not re.search(r'(?i)\s(singh|kaur|kumar|devi|rani)\b',nm) else nm;gp=NM(re.sub(r'\b[a-zA-Z]{1,2}$','',' '.join(c['g'])) if 0 else ' '.join(c['g']))
    M=[]
    for i,(k,x) in enumerate(c['m']): M.append([k or str(i+1),NM(x)])
    o.append((c['d'],c['b'],gp,NM(nm),c['c'],M))
  return os.path.basename(f)[-20:-4],ds,len(P),o
if __name__=='__main__':
  F=sorted(glob.glob(B+'/dl3/xml/pb/*.xml'))
  with Pool(4) as p: R=p.map(doc,F,chunksize=2)
  for n,d,k,o in R: print(n,d,k,'heads',len(o),'named',sum(1 for x in o if x[3] and x[2]),'members',sum(len(x[5]) for x in o))
  pickle.dump(R,open(B+'/out/pb24.pkl','wb'))
  import random;random.seed(4)
  for n,d,k,o in random.sample(R,8): print(n,[x[:5]+(x[5][:2],) for x in random.sample(o,3)])
