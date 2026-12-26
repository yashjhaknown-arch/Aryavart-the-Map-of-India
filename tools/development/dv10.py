# the lines for the map, simplified and packed -> data/devl.json
import pickle,shapely,numpy as np,json,re,collections
O=pickle.load(open('out/dv/disp.pkl','rb'));TOL=dict(nh=.0028,rl=.0032,xp=.0014,bu=.0014,rf=.002,rb=.0016,mt=.0006);PR=dict(nh=1e3,rl=1e3)
m=lambda g:shapely.transform(g,lambda c:np.c_[c[:,0]*.92,c[:,1]]*111.32).length
HI={'ग़ाज़ीपुर - बलिया - मांझी घाट एक्सप्रेसवे':'Ghazipur–Ballia–Manjhi expressway','वाराणसी - कोलकाता एक्सप्रेसवे':'Varanasi–Kolkata expressway','बुंदेलखंड एक्सप्रेसवे':'Bundelkhand expressway','Bundelkhand Expressway बुंदेलखंड एक्सप्रेसवे':'Bundelkhand expressway','Samruddhi Mahamarg':'Mumbai–Nagpur (Samruddhi) expressway','Outer Ring Road':'Outer ring road, Hyderabad','EC7 Bilaspur Ranchi':'Bilaspur–Ranchi corridor','WDFC':'Western freight corridor','Dedicated Freight Corridor':'Freight corridor','Western Dedicated Freight Corridor':'Western freight corridor','Eastern Dedicated Freight Corridor':'Eastern freight corridor','Mumbai–Ahmedabad high-speed rail (under construction)':'Mumbai–Ahmedabad high-speed line','Under Conversion':'Line being widened','Nagpur Goa Expressway(Shatipeeth Express Way)':'Nagpur–Goa (Shaktipeeth) expressway'}
DEF=dict(xp='Access-controlled road',bu='Highway being built',rb='Railway line being built',mt='Metro line',rf='Freight corridor',rl='Railway line')
def nice(c,n):
    if c=='nh':r=re.match(r'^\d+[A-Z]*',n);return 'NH '+r[0] if r else 'National highway'
    if n in HI:return HI[n]
    if n in('-','') or re.search(r'[^\x00-\u024f–—’→]',n):return DEF[c]
    n=re.sub(r'\s*\((under construction|u/c|proposed|[\d.]+ ?km)\)|,? Tunnel No.*$|Under Construction| Access Controlled Super Communication','',n,flags=re.I);n=re.sub(r'^Line-?\s?(\w+):\s*',r'Metro line \1: ',n) if c in('rb','mt') else n
    n=re.sub(r'\s*→\s*| - ','–',n).replace('Expressway','expressway').replace('Railway Line','railway line').replace('New Line','new line').strip()
    return n
def enc(c,p):
    o=[];l=[0,0]
    for q in np.round(np.asarray(c)*p).astype(int):
        for i in(0,1):
            d=int(q[i])-l[i];l[i]=int(q[i]);v=d<<1 if d>=0 else ~(d<<1)
            while v>=32:o.append(chr((32|(v&31))+63));v>>=5
            o.append(chr(v+63))
    return ''.join(o)
from topo import feats
DK=list(json.load(open('out/dev/dev.json'))['d']);IX={k:i for i,k in enumerate(DK)};DG=list(feats('./site/data/local.json'));DT=shapely.STRtree([g for _,g in DG]);DI=[IX[p['i']] for p,_ in DG]
def runs(c,p):
    c=np.asarray(c);mid=shapely.points((c[1:]+c[:-1])/2);near=DT.query_nearest(mid,all_matches=False)[1];d=[DI[i] for i in near];o=[];a=0
    for i in range(1,len(d)+1):
        if i==len(d) or d[i]!=d[a]:o+=[d[a],enc(c[a:i+1],p)];a=i
    return o
R={};nv=0
for c in('nh','rl','xp','bu','rf','rb','mt'):
    B=collections.OrderedDict()
    for (k,n),L in O.items():
        if k!=c:continue
        for g in L:
            if m(g)<(1.2 if c in('nh','rl') else .5):continue
            s=shapely.simplify(g,TOL[c]);nv+=len(s.coords);B.setdefault(nice(c,n),[]).extend(runs(s.coords,PR.get(c,1e4)))
    R[c]=[[n]+v for n,v in B.items()];print(c,len(R[c]),sum(len(x)//2 for x in R[c]))
R['nh']=[x for x in R['nh']]
j=json.dumps(R,ensure_ascii=False,separators=(',',':'));open('out/dev/devl.json','w').write(j);print(len(j.encode()),'bytes',nv,'vertices',[x[0] for x in R['bu']][:40])
