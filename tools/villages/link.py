# generic council linker: rows (district, block, council) -> council code, by exact then close spelling inside the matched districts
import pandas as pd,re,collections
from rapidfuzz import fuzz,process
k=lambda s:re.sub(r'(.)\1+',r'\1',re.sub('[^a-z0-9]','',str(s).lower()).replace('ee','i').replace('oo','u').replace('w','v').replace('sh','s').replace('th','t').replace('dh','d').replace('bh','b').replace('ph','f').replace('kh','k').replace('gh','g').replace('ch','c').replace('aa','a').replace('zh','l'))
RM={'i':'1','ii':'2','iii':'3','iv':'4','v':'5','vi':'6'}
def kk(s): # keep roman-numeral suffixes apart
  s=str(s).lower().strip();m=re.search(r'[\s\-(]+(iii|ii|iv|vi|v|i|[1-6])\)?$',s);n=''
  if m: n=RM.get(m[1],m[1]);s=s[:m.start()]
  return k(s)+n
class Link:
  def __init__(s,B,M,cat,st):
    g=M[M.st==st];s.names=collections.defaultdict(set);s.dt={};s.blk={}
    for c,nc in(('gp','gp_name'),('gp2','GP_NAME')):
      for q,x,z,w in zip(g[c],g[nc],g.block_name,g.dt):
        if q in('nan','None') or q is None: continue
        if isinstance(x,str): s.names[q].add(kk(x))
        s.dt.setdefault(q,w);s.blk.setdefault(q,k(z))
    for q,x in zip(cat.lgd_gp_code.astype(str),cat.gp_name):
      if q in s.dt: s.names[q].add(kk(x))
    s.ex=collections.defaultdict(list)
    for q,h in s.names.items():
      for x in h: s.ex[x].append(q)
  def run(s,U,fz=86): # U: list of (d,b,g); returns {(d,b,g):(code,how)}
    U=list(dict.fromkeys(U));dv=collections.defaultdict(collections.Counter);bv=collections.defaultdict(collections.Counter)
    for d,b,g in U:
      h=s.ex.get(kk(g),[])
      if 0<len(h)<=8:
        for q in h: dv[k(d)][s.dt[q]]+=1/len(h);bv[k(d)+k(b)][s.blk[q]]+=1/len(h)
    dm={a:{z for z,v in c.items() if v>=.12*sum(c.values())} for a,c in dv.items()};bm={a:c.most_common(1)[0][0] for a,c in bv.items()};res={};used=set();rest=U;by=collections.defaultdict(list)
    for q,d in s.dt.items(): by[d].append(q)
    for th in(100,fz):
      left=[]
      for r in rest:
        d,b,g=r;ds=dm.get(k(d),set());x=kk(g);bb=bm.get(k(d)+k(b));P=s.ex.get(x,[]) if th==100 else [q for z in ds for q in by[z]];sc=[]
        for q in P:
          if q in used or s.dt[q] not in ds: continue
          f=100 if th==100 else max((fuzz.ratio(x,h) for h in s.names[q] if h and h[-1:].isdigit()==x[-1:].isdigit() and (not x[-1:].isdigit() or x[-1]==h[-1])),default=0)
          if f>=th: sc.append((f+(8 if s.blk[q]==bb else 0),q))
        sc.sort(reverse=True)
        if sc and (len(sc)==1 or sc[0][0]-sc[1][0]>=4): q=sc[0][1];used.add(q);res[r]=(q,'name' if th==100 else 'close')
        else: left.append(r)
      rest=left
    return res,rest,{a:sorted(z) for a,z in dm.items()}
