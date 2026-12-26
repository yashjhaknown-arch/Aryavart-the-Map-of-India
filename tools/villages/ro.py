# romaniser: learned word pairs first, then rules
import re,collections,unicodedata as U,pickle
TV={'அ':'a','ஆ':'a','இ':'i','ஈ':'i','உ':'u','ஊ':'u','எ':'e','ஏ':'e','ஐ':'ai','ஒ':'o','ஓ':'o','ஔ':'au'}
TM={'ா':'a','ி':'i','ீ':'i','ு':'u','ூ':'u','ெ':'e','ே':'e','ை':'ai','ொ':'o','ோ':'o','ௌ':'au'}
TC={'க':'k','ங':'n','ச':'s','ஞ':'n','ட':'t','ண':'n','த':'th','ந':'n','ப':'p','ம':'m','ய':'y','ர':'r','ல':'l','வ':'v','ழ':'zh','ள':'l','ற':'r','ன':'n','ஜ':'j','ஷ':'sh','ஸ':'s','ஹ':'h'}
KV=dict(zip('ಅಆಇಈಉಊಎಏಐಒಓಔ',['a','a','i','i','u','u','e','e','ai','o','o','au']));KM=dict(zip('ಾಿೀುೂೆೇೈೊೋೌೃ',['a','i','i','u','u','e','e','ai','o','o','au','ru']))
KC=dict(zip('ಕಖಗಘಙಚಛಜಝಞಟಠಡಢಣತಥದಧನಪಫಬಭಮಯರಲವಶಷಸಹಳ',['k','kh','g','gh','n','ch','chh','j','jh','n','t','th','d','dh','n','t','th','d','dh','n','p','ph','b','bh','m','y','r','l','v','sh','sh','s','h','l']))
def ind(w,V,Mt,C,vir):
  o='';p=0
  for i,c in enumerate(w):
    if c in C:
      if p:o+='a'
      k=C[c]
      if C is TC and i and w[i-1]!=vir and i+1<len(w) and w[i+1]!=vir: k={'k':'g','t':'d','p':'b'}.get(k,k)
      o+=k;p=1
    elif c in Mt: o+=Mt[c];p=0
    elif c==vir: p=0
    else:
      if p:o+='a'
      p=0;o+=V.get(c,'m' if c=='ಂ' else c if ord(c)<128 else '')
  return o+('a' if p else '')
na=re.compile(r'[^\x00-\x7f]');SP=re.compile(r'[\s\u200b-\u200f\xa0]+');DEV=re.compile('[\u0900-\u097f]')
DG={0x966+i:str(i) for i in range(10)}
n=lambda s:SP.sub(' ',U.normalize('NFC',str(s).translate(DG)).replace('\u200d','').replace('\u200c','')).strip()
tok=lambda s:[t for t in re.split(r'[\s.,/()\-:;‘’“”"\'`_|*]+',n(s)) if t]
class Ro:
  def __init__(s): s.d=collections.defaultdict(collections.Counter);s.D={};s.miss=collections.Counter();s.hit=0
  def learn(s,a,b,w=1):
    for x,y in zip(a,b):
      if isinstance(x,str) and isinstance(y,str) and na.search(x) and not na.search(y):
        p,q=tok(x),tok(y)
        if len(p)==len(q):
          for i,j in zip(p,q):
            if na.search(i) and j.isalpha(): s.d[i][j.lower()]+=w
  def done(s,dev): s.D={k:c.most_common(1)[0][0] for k,c in s.d.items()};s.dev=dev
  def w(s,t):
    if not na.search(t): return t
    if t in s.D: s.hit+=1;return s.D[t]
    s.miss[t]+=1
    if DEV.search(t): r=s.dev(t)
    elif re.search('[\u0b80-\u0bff]',t): r=ind(t,TV,TM,TC,'்')
    elif re.search('[\u0c80-\u0cff]',t): r=ind(t,KV,KM,KC,'್')
    else: r=''.join(c for c in U.normalize('NFKD',t) if ord(c)<128)
    return na.sub('',r)
  def __call__(s,x):
    if not isinstance(x,str): return ''
    x=n(x)
    if na.search(x): x=' '.join(s.w(t) for t in tok(x))
    x=re.sub(r'\s+',' ',x.replace('.',' ')).strip(' ,-')
    return ' '.join((w[:1].upper()+w[1:].lower()) for w in x.split())
