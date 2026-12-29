import json,re,csv,collections,sys
import numpy as np,math
M='work/more/';sys.argv=['x'];exec(open('tools/nature/lists.py').read().split('# institutes')[0].replace("print(","(lambda *a,**k:0)("))
sys.path.insert(0,'tools/people');import dm
rad=math.pi/180;sc=1000/((97.6-68)*rad);my=lambda y:math.log(math.tan(math.pi/4+y*rad/2));y0=my(37.3);xy=lambda lo,la:[round((lo-68)*rad*sc,1),round((y0-my(la))*sc,1)]
O=json.load(open(M+'nature1.json'));sea={'ap','tn','od','wb','gj','mh','ka','kl','ga','py','an','ld','dn'}
for s in O['storm']:
    if s[4] and s[4][0].split('-')[1] not in sea:s[4]=None
TG=[];n0=lambda s:float(re.sub(r'[^\d.]','',s) or 0)
for n,y,st,la,lo,q in T:
    n=re.sub(r'\{\{efn.*','',n).replace('&ndash;','–').strip();ss=[dm.st(x.strip()) for x in re.split(r',|/| and |&',st)]
    if None in ss:
        import builtins;builtins.print('state?',n,st)
    TG.append([n,[s for s in ss if s],int(re.match(r'\d{4}',y).group(0)) if re.match(r'\d{4}',y) else 0,*xy(lo,la),int(n0(q[0])) if q[0] not in('','-','—') else None,round(n0(q[1])),round(n0(q[3]))])
WH=[]
for x in W:
    if x[0].startswith('style='):continue
    j=next((j for j,y in enumerate(x) if j>=2 and re.match(r'\s*\d+(rev|bis|ter)*\s*;',y)),None)
    if j is None:continue
    i=re.match(r'\s*(\d+)',x[j]).group(1);ty=re.search(r'\((\w+)\)',x[j]).group(1);nm=re.sub(r'^scope=.*?\|\s*|\{\{asterisk\}\}','',x[0]).strip();pts=[]
    for lo,la,l,idd in C.get(i,[]):
        if 66<lo<98 and 6<la<37.5 and not any(abs(lo-a)+abs(la-b)<.12 for a,b in pts):pts.append((lo,la))
    WH.append([nm,[dm.st(s.strip()) for s in x[j-2].split(',')],int(x[j-1]),{'cultural':0,'natural':1,'mixed':2}[ty],int(i),[xy(*p) for p in pts[:12]]])
O['tiger']=TG;O['whs']=WH
import builtins
builtins.print(len(TG),sum(t[5] or 0 for t in TG),TG[1],[t[0] for t in TG if not t[1]]);builtins.print(len(WH),[w[:5] for w in WH if not w[5] or None in w[1]]);builtins.print({w[0]:len(w[5]) for w in WH if len(w[5])>1})
p='data/nature.json';json.dump(O,open(p,'w'),ensure_ascii=False,separators=(',',':'));import os,gzip;builtins.print(os.path.getsize(p),len(gzip.compress(open(p,'rb').read())),{k:len(json.dumps(v,separators=(',',':'))) for k,v in O.items()})
