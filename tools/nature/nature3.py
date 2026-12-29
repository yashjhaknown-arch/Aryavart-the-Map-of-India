# the rain once more, with the faulty points of the grid left out
# in: rain.npz (rain.py), power.npy and qc.npz (qc.py, qc2.py), data/nature.json -> data/nature.json, data/rain.json, data/rain.webp, data/monsoon.webp
import numpy as np,json,math,os,sys,gzip,warnings;warnings.filterwarnings('ignore')
from PIL import Image
from scipy import ndimage as nd
from shapely import contains_xy
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
B='work/more/';W='';sys.path[:0]=[W+'tools/development']
from topo import feats
Z=[(a['i'],a['n'],g) for a,g in feats('work/local.json')];O=json.load(open(W+'data/nature.json'))
rad=math.pi/180;sc=1000/((97.6-68)*rad);my=lambda y:np.log(np.tan(np.pi/4+np.asarray(y)*rad/2));y0=float(my(37.3))
z=np.load(B+'rain.npz');A=z['A'].astype(float);yy=[int(y) for y in z['y']];lat=6.5+.25*np.arange(129);lon=66.5+.25*np.arange(135);LO,LA=np.meshgrid(lon,lat);q=np.load(B+'qc.npz');r,R,p=q['r'],q['R'],q['p'];M=A[:,5:9].sum(1);N0=np.nanmedian(M,0)
# parts with hardly a gauge: Ladakh and what lies beyond the line of control
NO=[i for i,n,g in Z if i.split('-')[1]=='la' or n in('Muzaffarabad','Mirpur')];print('no figure:',NO);far=np.zeros(N0.shape,bool)
for i,n,g in Z:
    if i in NO:far|=contains_xy(g,LO,LA)
from shapely.geometry import box
IND=unary_union([g for _,_,g in Z]);north=box(71.5,32.3,81,38).difference(unary_union([g for i,_,g in Z if i not in NO])).simplify(.012);north=unary_union([g for g in getattr(north,'geoms',[north]) if g.area>.02]);far|=contains_xy(north,LO,LA)
pth=lambda g:''.join('M'+'L'.join('%.1f %.1f'%((x-68)*rad*sc,(y0-float(my(y)))*sc) for x,y in list(q.coords)[:-1])+'Z' for e in getattr(g,'geoms',[g]) for q in [e.exterior,*e.interiors]);inn=contains_xy(IND.buffer(.2),LO,LA);land=~np.isnan(N0)&(N0>=20)&inn&~far
G=np.sqrt((r/R)*(r/p));hi=(r>1.3)&(G>1.9)&((p<1.4)|(r/p>2.6));lo=(r<.7)&(G<.53)&(p>.6)&(R>.55);bad=(hi|lo)&land;near=(((G>1.45)&(r>1.2))|((G<.7)&(r<.85)))&land
for k in range(35):
    l,n=nd.label(bad[k],np.ones((3,3)));s=nd.sum(bad[k],l,range(1,n+1)) if n else [];core=np.isin(l,[i+1 for i,v in enumerate(s) if v>=4]);bad[k]=nd.binary_dilation(core,np.ones((3,3)),iterations=3,mask=near[k]|core)
print('left out %.2f%% of all points and years'%(100*bad[:,land].mean()),{y:int(b.sum()) for y,b in zip(yy,bad) if b.sum()>30})
A=np.where(bad[:,None],np.nan,A);A[:,:,~land]=np.nan
NN=np.nanmean(A[:30],0);n4=NN[5:9].sum(0)
def fill(a):
    i=nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True);b=a[tuple(i)];s=nd.gaussian_filter(b,1.2);return np.where(np.isnan(a),s,b)
# a hole of one year is closed with the share of its surroundings
S=np.stack([fill(A[k][5:9].sum(0)/n4) for k in range(35)])
w,h=200,218;X=(np.arange(w)+.5)*1000/w;Yp=(np.arange(h)+.5)*1090/h;lx=X/(rad*sc)+68;ly=(2*np.arctan(np.exp(y0-Yp/sc))-math.pi/2)/rad;I,J=np.meshgrid((ly-6.5)/.25,(lx-66.5)/.25,indexing='ij');at=lambda a:nd.map_coordinates(a,[I,J],order=1,mode='nearest')
F=[np.square(at(np.sqrt(fill(NN[m])))) for m in range(12)];MX=round(max(f.max() for f in F));im=np.zeros((h*3,w*4),np.uint8)
for m,a in enumerate(F):im[(m//4)*h:(m//4+1)*h,(m%4)*w:(m%4+1)*w]=np.round(255*np.sqrt(np.clip(a/MX,0,1)))
Image.fromarray(im).convert('RGB').save(W+'data/rain.webp',lossless=True,quality=100,method=6);im=np.zeros((h*5,w*7),np.uint8)
for k in range(35):im[(k//7)*h:(k//7+1)*h,(k%7)*w:(k%7+1)*w]=np.round(np.clip(100*at(nd.gaussian_filter(S[k],1.15)),0,250))
Image.fromarray(im).convert('RGB').save(W+'data/monsoon.webp',quality=84,method=6)
# all of India, the states and the districts
wt=np.cos(np.radians(LA));ins=contains_xy(IND,LO,LA)&land;av=lambda a,k:float((a*wt)[k].sum()/wt[k].sum());ann=NN.sum(0);ys=[[y,round(100*av(S[k]*n4,ins)/av(n4,ins),1)] for k,y in enumerate(yy)]
mon=[round(av(NN[m],ins),1) for m in range(12)];print('year',round(sum(mon)),'June to September',round(sum(mon[5:9])),mon);print(ys)
grid=np.array([(a,b) for a in np.arange(68,97.6,.05) for b in np.arange(6.5,37.4,.05)]);fm=[fill(NN[m]) for m in range(12)];f4=fill(n4);bf=[nd.gaussian_filter(b.astype(float),.01) for b in bad];D={};E={};b36='0123456789abcdefghijklmnopqrstuvwxyz'
enc=lambda v,n:''.join(b36[v//36**k%36] for k in range(n-1,-1,-1));SA={}
for i,n,g in Z:
    if i in NO:continue
    bx=g.bounds;P=grid[(grid[:,0]>=bx[0])&(grid[:,0]<=bx[2])&(grid[:,1]>=bx[1])&(grid[:,1]<=bx[3])];P=P[contains_xy(g,P[:,0],P[:,1])] if len(P) else P
    if not len(P):c=g.representative_point();P=np.array([[c.x,c.y]])
    a=[(P[:,1]-6.5)/.25,(P[:,0]-66.5)/.25];s=lambda f:float(nd.map_coordinates(f,a,order=1,mode='nearest').mean());m=[s(f) for f in fm];t4=s(f4);yr=[]
    for k in range(35):gap=float(nd.map_coordinates(bad[k].astype(float),a,order=0,mode='nearest').mean());yr.append(None if gap>.4 else round(100*s(S[k]*f4)/t4))
    D[i]=[round(sum(m)),round(100*t4/sum(m)),yr[34]];E[i]=''.join('zz' if v is None else enc(min(v,1290),2) for v in yr)+''.join(enc(round(v),3) for v in m)
    e=SA.setdefault(i.split('-')[1],[0,0,0]);ar=len(P)*math.cos(math.radians(P[:,1].mean()));e[0]+=ar;e[1]+=ar*sum(m);e[2]+=ar*t4
ST={c:[round(v[1]/v[0]),round(100*v[2]/v[1])] for c,v in SA.items()};print(sorted(ST.items(),key=lambda x:-x[1][0]))
O['rain']={'mx':MX,'m':mon,'y':ys,'d':D,'s':ST,'no':NO,'np':pth(north),'out':round(100*float(bad[:,land].mean()),1)};json.dump(E,open(W+'data/rain.json','w'),separators=(',',':'))
print('districts with a gap',sum('zz' in v[:70] for v in E.values()),[ (i,[yy[k] for k in range(35) if v[2*k:2*k+2]=='zz']) for i,v in E.items() if 'pune' in i or 'karur' in i or 'east-khasi' in i or 'amreli' in i]);V=np.array([[int(v[2*k:2*k+2],36) if v[2*k:2*k+2]!='zz' else np.nan for k in range(35)] for v in E.values()]);K=list(E);o=np.dstack(np.unravel_index(np.argsort(-np.nan_to_num(V).ravel())[:16],V.shape))[0];print('largest',[(K[a],yy[b],int(V[a,b])) for a,b in o]);V2=np.where(np.isnan(V),999,V);o=np.dstack(np.unravel_index(np.argsort(V2.ravel())[:16],V.shape))[0];print('smallest',[(K[a],yy[b],int(V[a,b])) for a,b in o])
for w_ in O['whs']:w_[0]=w_[0].replace('Mound-Burial system','Mound-Burial System')
for t in O['tiger']:t[0]=t[0].replace('Sunderbans','Sundarbans')
json.dump(O,open(W+'data/nature.json','w'),ensure_ascii=False,separators=(',',':'))
for f in('nature.json','rain.json','rain.webp','monsoon.webp'):b=open(W+'data/'+f,'rb').read();print(f,len(b),len(gzip.compress(b)))
