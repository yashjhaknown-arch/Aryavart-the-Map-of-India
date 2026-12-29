"""The real height of every river from its source to its mouth, and a coloured picture of the land.
heights.py RIVERS.json ELEVATION_FOLDER ELEV.webp      adds "z" to the river file: [highest, lowest, 41 letters], heights in metres above the sea
Heights: Terrain Tiles (Mapzen/AWS: SRTM, GMTED2010, ETOPO1), zoom 7, one pixel about 1.2 km. The lowest ground beside the drawn line counts, and a river never climbs."""
import json,sys,math,os
import numpy as np
from PIL import Image
from scipy.ndimage import minimum_filter,gaussian_filter,label,distance_transform_edt
RJ,EL,OUT=sys.argv[1:4];Z=7;n=2**Z;T={tuple(map(int,f[:-4].split('_'))):f for f in os.listdir(EL)};X0=min(k[0] for k in T);X1=max(k[0] for k in T);Y0=min(k[1] for k in T);Y1=max(k[1] for k in T);G=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
for (x,y),f in T.items():
    a=np.asarray(Image.open(EL+'/'+f).convert('RGB')).astype(np.float32);G[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
# holes in the tiles (lakes without a height) are not sea: they take the height of the nearest ground
def holes(G):
    lb,k=label(G<=0);w=np.bincount(lb.ravel());w[0]=0;sea=lb==w.argmax();hole=(G<=0)&~sea;far=distance_transform_edt(~sea);hole&=far>25;i=distance_transform_edt(hole,return_distances=False,return_indices=True);print('holes',int(hole.sum()),'pixels');return np.where(hole,G[tuple(i)],G)
G=np.maximum(0,holes(G));M=minimum_filter(G,3)
px=lambda lo:((lo+180)/360*n-X0)*256;py=lambda la:((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n-Y0)*256
TQ='!#$%&()*+,-./0123456789:;=?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]^_`abcdefghijklmnopqrstuv'
def un(s):
    o=[];j=0
    while j<len(s):
        r=h=0
        while 1:
            b=ord(s[j])-63;j+=1;r|=(b&31)<<h;h+=5
            if b<=31:break
        o.append(~(r>>1) if r&1 else r>>1)
    return o
def line(s):
    v=un(s);x=y=0;o=[]
    for i in range(0,len(v),2):x+=v[i];y+=v[i+1];o.append((x/1e3,y/1e3))
    return o
d=json.load(open(RJ,encoding='utf-8'));z=[];show={};head=next(r for r in d['r'] if r[0]=='Bhagirathi' and r[5]==0) # the Ganga is counted from the spring of the Bhagirathi
for r in d['r']:
    P=[]
    if r[0]=='Ganga':
        for j in range(7,len(head),2):P+=line(head[j+1])
    for j in range(7,len(r),2):P+=line(r[j+1])
    c=[0]
    for a,b in zip(P,P[1:]):
        e=math.hypot((b[0]-a[0])*math.cos(math.radians(a[1])),b[1]-a[1]);c.append(c[-1]+(e if e<.18 else 0))
    if c[-1]<=0:z.append(0);continue
    t=np.linspace(0,c[-1],401);lo=np.interp(t,c,[p[0] for p in P]);la=np.interp(t,c,[p[1] for p in P]);h=np.array([M[int(py(b)),int(px(a))] for a,b in zip(lo,la)])
    h=np.minimum.accumulate(h);h=np.interp(np.linspace(0,400,41),np.arange(401),h);h0,h1=float(h[0]),float(h[-1]);q=''.join(TQ[int(round(80*(v-h1)/(h0-h1))) if h0>h1 else 0] for v in h);z.append([round(h0),round(h1),q])
    if r[1]==1 and r[3]>700:show[r[0]]=(round(h0),round(h[10]),round(h[20]),round(h1))
d['z']=z;json.dump(d,open(RJ,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print(show);print(os.path.getsize(RJ))
# ---- how high the land is, one pixel about 6 km: grey 0 is the sea, 255 is 6,500 m, on a root scale
R=math.pi/180;sc=1000/((97.6-68)*R);my=lambda y:math.log(math.tan(math.pi/4+y*R/2));y0=my(37.3);a,b=px(68),px(97.6)
top=y0;bot=y0-1090/sc;fy=lambda m:((1-m/math.pi)/2*n-Y0)*256;c0,c1=fy(top),fy(bot);E=np.sqrt(np.clip(gaussian_filter(G,1.6),0,6500)/6500)*255
im=Image.fromarray(E.astype(np.uint8)).resize((500,545),Image.LANCZOS,box=(a,c0,b,c1));im.save(OUT,quality=55,method=6);print(OUT,os.path.getsize(OUT))
