# Himachal 2026: council, head (names only; addresses and phone numbers are never kept) -> out/hp26.pkl
import sys,re,glob,collections,pickle,unicodedata as U
B=sys.argv[1];sys.path.insert(0,B);from xr import *
HON=r'(?:श्रीमती|श्रीमति|सुश्री|कुमारी|कु0|श्री|at|sit|ait|sft|sf|ot)';STOP=r'(?:पत्नी|धर्मपत्नी|सुपुत्र|सपुत्र|सुपुत्री|सपुत्री|पुत्री|पुत्र|विधवा|पति|पिता|गांव|गाँव|ग्राम|निवासी|डाकघर|डा0|दूरभाष|वार्ड|पंचायत|Wat|W/o|S/o)'
SEC=[];cur=None
for f in sorted(glob.glob(B+'/dl3/xml/hp/*2026-06-0[68]*')):
  day=f[-14:-12]
  for i,W in enumerate(pages(f)):
    if day=='06' and not 24<=i<54: continue
    R=rows(W);cut=[]
    for y,q in R:
      s=' '.join(w[4] for w in q)
      m=re.search(r'विकास ?खण्ड\W*([^\s,|।”"]+)',s)
      if m and len(s)<95 and y>250 and not re.search('शक्तियों|प्रयोग|दिनांक',s): cut.append((y,m[1]))
    cut=[(0,None)]+cut
    for a,(y0,b) in enumerate(cut):
      if b: 
        if not cur or cur['b']!=b: cur=dict(b=b,d='shimla' if day=='08' and i>=147 else 'chamba',p=[]);SEC.append(cur)
      y1=cut[a+1][0] if a+1<len(cut) else 9999
      if cur: cur['p'].append([w for w in W if y0+(150 if b else 0)<w[1]<y1-15 and w[1]>285])
def col(W,a,b): 
  o=[]
  for y,q in rows([w for w in W if a<=w[0]<b]): o.append((y,q[0][0],' '.join(w[4] for w in q)))
  return o
OUT=[]
for s in SEC:
  G=[];H=[];off=0
  for W in s['p']:
    W=[w for w in W if w[4] not in('|','।')]
    X=collections.Counter(round(w[0]/12) for w in W if re.match(r'^श्री(मती)?$',w[4]));pk=lambda a,b:max(((X[x]+X[x+1]+X[x-1],x*12) for x in range(a//12,b//12)),default=(0,0))
    m=pk(1420,1800);p=pk(560,800);u=pk(840,1160)
    if m[0]<2: off+=4000;continue
    up=u[1]-14 if u[0] else 950;xp=(p[1]-14) if p[0] else None
    if xp is None: L=sorted(w[0] for w in W if 560<w[0]<800);xp=(L[len(L)//5]-12) if L else 640
    for y,x,t in col(W,xp,up): H.append((off+y,t.split('|')[0]))
    for y,x,t in col(W,330,xp-6): G.append((off+y,x,re.sub(r'^\W*\d+\W*','',t.split('|')[0] or t)))
    off+=4000
  txt='';pos=[]
  for y,t in H: pos.append((len(txt),y));txt+=t+' '
  heads=[];last=-1
  for m in re.finditer(rf'(?:^|(?<=\s))({HON})\s+((?:(?!{STOP}|{HON}\s)\S+\s+){{1,4}}?)(?={STOP})',txt):
    pre=txt[:m.start()].split()[-1:] ;pre=pre[0] if pre else ''
    if re.search('पत्नी|पुत्र|पति|विधवा|पिता|पुत्री',pre): continue
    y=max(p for p in pos if p[0]<=m.start())[1];heads.append((y,m[2].strip()))
  gp=[]
  for y,x,t in G:
    t=t.strip(' .|-0123456789')
    if len(re.findall('[\u0900-\u097f]',t))<2: continue
    if gp and y-gp[-1][1]<75: gp[-1][2]+=' '+t;gp[-1][1]=y
    else: gp.append([y,y,t])
  print(s['d'],s['b'],'pages',len(s['p']),'councils',len(gp),'heads',len(heads),[g[2] for g in gp[:5]],[h[1] for h in heads[:5]]);OUT.append((s['d'],s['b'],gp,heads))
pickle.dump(OUT,open(B+'/out/hp26.pkl','wb'))
