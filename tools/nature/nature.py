# rain, cyclones, earthquakes, forests, tiger reserves and world heritage sites -> data/nature.json, data/rain.webp, data/monsoon.webp
import json,re,sys,csv,math,collections,datetime
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import Point
from shapely.strtree import STRtree
from shapely import contains_xy
B='work/more/';W='';sys.path[:0]=['tools/people','tools/development']
import dm,lf1
from topo import feats
Z=list(feats('work/local.json'));P=[z[0]['i'] for z in Z];G=[z[1] for z in Z];TR=STRtree(G)
rad=math.pi/180;sc=1000/((97.6-68)*rad);my=lambda y:np.log(np.tan(np.pi/4+np.asarray(y)*rad/2));y0=float(my(37.3))
px=lambda lon:(np.asarray(lon)-68)*rad*sc;py=lambda lat:(y0-my(lat))*sc
OUT={}
# ---- rain ----
z=np.load(B+'rain.npz');A=z['A'];yy=list(z['y']);N=np.nanmean(A[[1991<=y<=2020 for y in yy]],0);lat=6.5+.25*np.arange(129);lon=66.5+.25*np.arange(135)
def fill(a):
    i=nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True);b=a[tuple(i)];s=nd.gaussian_filter(b,1.2);return np.where(np.isnan(a),s,b)
w,h=200,218;X=(np.arange(w)+.5)*1000/w;Yp=(np.arange(h)+.5)*1090/h;LO=X/(rad*sc)+68;LA=(2*np.arctan(np.exp(y0-Yp/sc))-math.pi/2)/rad;ci=(LA-6.5)/.25;cj=(LO-66.5)/.25;I,J=np.meshgrid(ci,cj,indexing='ij')
def warp(a,f=lambda v:v,g=lambda v:v):return g(nd.map_coordinates(f(fill(a)),[I,J],order=1,mode='nearest'))
MX=float(np.nanmax(N));fr=[np.clip(warp(N[m],np.sqrt,np.square),0,MX) for m in range(12)]
im=np.zeros((h*3,w*4),np.uint8)
for m,a in enumerate(fr):im[(m//4)*h:(m//4+1)*h,(m%4)*w:(m%4+1)*w]=np.round(255*np.sqrt(a/MX))
Image.fromarray(im).convert('RGB').save(W+'data/rain.webp',lossless=True,quality=100,method=6)
nm=N[5:9].sum(0);im=np.zeros((h*5,w*7),np.uint8);wt=np.cos(np.radians(lat))[:,None]*np.ones(135);ok=~np.isnan(A).any((0,1));av=lambda g:float((g*wt)[ok].sum()/wt[ok].sum());ys=[]
for k,y in enumerate(yy):
    r=A[k][5:9].sum(0);im[(k//7)*h:(k//7+1)*h,(k%7)*w:(k%7+1)*w]=np.round(np.clip(warp(100*r/np.maximum(nm,20)),0,250));ys.append([int(y),round(100*av(r)/av(nm),1)])
Image.fromarray(im).convert('RGB').save(W+'data/monsoon.webp',lossless=False,quality=82,method=6)
grid=[(float(a),float(b)) for a in np.arange(68,97.6,.05) for b in np.arange(6.5,37.4,.05)];D={}
ga=np.array(grid);ANN=fill(N.sum(0));MON=fill(nm);L25=fill(A[yy.index(2025)][5:9].sum(0))
mi=[[fill(N[m]) for m in range(12)]][0]
for i,g in zip(P,G):
    bx=g.bounds;q=ga[(ga[:,0]>=bx[0])&(ga[:,0]<=bx[2])&(ga[:,1]>=bx[1])&(ga[:,1]<=bx[3])];q=q[contains_xy(g,q[:,0],q[:,1])] if len(q) else q
    if not len(q):c=g.representative_point();q=np.array([[c.x,c.y]])
    a=[(q[:,1]-6.5)/.25,(q[:,0]-66.5)/.25];s=lambda f:float(nd.map_coordinates(f,a,order=1,mode='nearest').mean());D[i]=[round(s(ANN)),round(100*s(MON)/s(ANN)),round(100*s(L25)/s(MON))]
OUT['rain']={'mx':round(MX),'m':[round(av(N[m]),1) for m in range(12)],'y':ys,'d':D}
o=sorted(D.items(),key=lambda x:-x[1][0]);print('wettest',o[:4],'driest',o[-4:],'max month',MX)
# ---- cyclones ----
R=csv.reader(open(B+'ib/ni.csv'));H=next(R);next(R);K={k:i for i,k in enumerate(H)};S=collections.OrderedDict()
for r in R:
    if int(r[K['SEASON']])>=1990:S.setdefault(r[0],[]).append(r)
fl=lambda r,k:float(r[K[k]]) if r[K[k]].strip() else None
def where(lo,la):
    p=Point(lo,la)
    for i in TR.query(p):
        if G[i].contains(p):return i
ST=[]
for sid,L in S.items():
    ndw=[fl(r,'NEWDELHI_WIND') for r in L];us=[fl(r,'USA_WIND') for r in L];y=int(L[0][K['SEASON']]);prov=all(v is None for v in ndw) and y>=2026;m=max([v for v in(us if prov else ndw) if v is not None],default=0)
    if m<34:continue
    n=L[0][K['NAME']].split(':')[-1].title();n='' if n=='Unnamed' else n;T=[];last=None;land=None;pw=None
    for r,a,u in zip(L,ndw,us):
        la,lo=fl(r,'NEWDELHI_LAT') or float(r[K['LAT']]),fl(r,'NEWDELHI_LON') or float(r[K['LON']]);v=u if prov else a
        pw=v if v is not None else pw
        if land is None and pw and pw>=28:
            i=where(lo,la)
            if i is not None:land=[P[i],r[K['ISO_TIME']][:10],round(pw)]
        hh=int(r[K['ISO_TIME']][11:13])
        if hh%6==0 and pw:T.append([round(float(px(lo)),1),round(float(py(la)),1),round(pw)])
    if len(T)<2:continue
    t=[r[K['ISO_TIME']][:10] for r in L]
    ST.append({'n':n,'a':t[0],'b':t[-1],'w':round(m),'l':land,'p':int(prov),'t':T,'s':'A' if L[0][K['SUBBASIN']]=='AS' else 'B'})
for s in ST:
    if s['a'][:7]=='1999-10' and s['w']>=140:s['n']='Odisha super cyclone'
def pack(T):
    o=[];x=y=w=0
    for a,b,c in T:q=(round(a*2),round(b*2),c);o+= [q[0]-x,q[1]-y,q[2]-w];x,y,w=q
    return o
print(len(ST),'cyclones',sum(s['l'] is not None for s in ST),'came ashore in India');c=collections.Counter(s['l'][0].split('-')[1] for s in ST if s['l']);print(c);print([ (s['n'],s['a'],s['w'],s['l']) for s in ST if s['w']>=90 or s['p']])
OUT['storm']=[[s['n'],s['a'],s['b'],s['w'],s['l'],s['p'],s['s'],pack(s['t'])] for s in ST]
# ---- earthquakes ----
E=[]
for r in csv.DictReader(open(B+'eq/eq.csv')):
    lo,la,m=float(r['longitude']),float(r['latitude']),float(r['mag'])
    if r['type']=='earthquake' and 67<=lo<=98.6 and 5<=la<=38.2:E.append((r['time'][:10],round(m,1),round(float(r['depth'] or 0)),round(float(px(lo)),1),round(float(py(la)),1),r['place'],lo,la))
# places: the marks of the letters that the catalogue lost are put back by hand for the few that are shown
FIX={'17 km NW of Bhach?u, India':'near Bhachau, Gujarat','21 km NNE of Muzaffar?b?d, Pakistan':'near Muzaffarabad'}
e0=datetime.date(1900,1,1);day=lambda s:(datetime.date.fromisoformat(s)-e0).days;q=[];last=0
for t,m,d,x,y,pl,lo,la in E:
    q+=[day(t)-last,round(m*10),d,round(x*2),round(y*2)];last=day(t)
OUT['quake']={'q':q,'n':len(E),'big':[[i,re.sub(r'\?','',FIX.get(e[5],e[5]))] for i,e in enumerate(E) if e[1]>=6.4]}
inI=[(e,where(e[6],e[7])) for e in E if e[1]>=6];inI=[(e[0],e[1],P[i]) for e,i in inI if i is not None];print(len(E),'earthquakes; 6 and more inside India:',len(inI),sorted(inI,key=lambda e:-e[1])[:16]);print(OUT['quake']['big'][:4],len(OUT['quake']['big']))
# ---- forests ----
F=json.load(open(B+'fsi.json'));L=[];V={}
OV=dict(lf1.OV);OV[('ts','Warangal')]='d-ts-warangal';OV[('up','Hathras/ Mahamaya Nagar')]='d-up-hathras';OV[('up','Kasganj/ Kanshiram Nagar')]='d-up-kasganj';S2={}
for s,RR in F.items():
    c=dm.st('dnhanddd' if 'Dadra' in s else s)
    for r in RR:
        n=re.sub(r'\*+|(?<=[a-z)])[HT]+\b|\bbased\b|\bby SoI\b','',r[0]).strip()
        if 'Total' in n:S2[c]=[r[2],r[6],r[7],r[8]]
        else:L.append((c,n));V[c,n]=[r[2],r[6],r[7],r[8]]
X=dm.match(L,OV,0);FO={}
for a,i in X.items():
    if i:FO[i]=V[a]
FO['d-ar-siang']=FO['d-ar-east-siang'];a,b=[v for (c,n),v in V.items() if c=='mh' and n.startswith('Mumbai')];FO['d-mh-mumbai']=[a[0]+b[0],a[1]+b[1],round(100*(a[1]+b[1])/(a[0]+b[0]),2),round((a[3] or 0)+(b[3] or 0),2)]
FQ={'d-as-bajali':'d-as-barpeta','d-ka-vijayanagar':'d-ka-ballari','d-pb-malerkotla':'d-pb-sangrur','d-nl-noklak':'d-nl-tuensang'}
for i,p in FQ.items():
    if i not in FO:FO[i]=FO[p]
print('forest',len(FO),[i for i in P if i not in FO],{k:v for k,v in S2.items()})
OUT['forest']={'d':{i:[round(v[2],1),v[3],round(v[1])] for i,v in FO.items()},'s':S2,'q':{**FQ,'d-ar-siang':'d-ar-east-siang'}}
json.dump(OUT,open(B+'nature1.json','w'),ensure_ascii=False,separators=(',',':'))
