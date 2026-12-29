# where the storms crossed the coast: of all the times the line between two points goes from the sea into India, once the wind has reached 34 knots, the one with the strongest wind
import json,math,sys,csv,collections,datetime
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
B='work/more/';W='';sys.path[:0]=[W+'tools/development']
from topo import feats
Z=[(a['i'],a['n'],g) for a,g in feats('work/local.json')];O=json.load(open(W+'data/nature.json'));IND=unary_union([g for _,_,g in Z])
T=STRtree([g for _,_,g in Z]);H=None;RW=csv.reader(open(B+'ib/ni.csv'));H=next(RW);next(RW);K={k:i for i,k in enumerate(H)};U=collections.OrderedDict()
for x in RW:
    if int(x[K['SEASON']])>=1990:U.setdefault(x[0],[]).append(x)
fl=lambda x,k:float(x[K[k]]) if x[K[k]].strip() else None;SEA={'ap','tn','od','wb','gj','mh','ka','kl','ga','py','an','ld','dn','dd'};new=[]
def dist(P):
    for i in T.query(P):
        if Z[i][2].contains(P):return Z[i][0]
C=IND.buffer(0)
for s in U.values():
    nw=[fl(x,'NEWDELHI_WIND') for x in s];us=[fl(x,'USA_WIND') for x in s];y=int(s[0][K['SEASON']]);pv=all(v is None for v in nw) and y>=2026;m=max([v for v in(us if pv else nw) if v is not None],default=0)
    if m<34:continue
    pt=[];lw=None
    for x,a,u in zip(s,nw,us):
        v=u if pv else a;lw=v if v is not None else lw;pt.append((fl(x,'NEWDELHI_LON') or float(x[K['LON']]),fl(x,'NEWDELHI_LAT') or float(x[K['LAT']]),lw,x[K['ISO_TIME']]))
    six=sum(1 for q in pt if int(q[3][11:13])%6==0 and q[2])
    if six<2:continue
    got=None;up=False
    for a,b in zip(pt,pt[1:]):
        up=up or max(a[2] or 0,b[2] or 0)>=34
        if not up or not a[2] or max(a[2],b[2] or 0)<28 or C.contains(Point(a[:2])):continue
        l=LineString([a[:2],b[:2]])
        if l.length==0 or not l.intersects(C):continue
        c=l.intersection(C);c=min(getattr(c,'geoms',[c]),key=lambda e:l.project(Point(e.coords[0])));P=Point(c.coords[0]);u=l.project(P)/l.length;Q=l.interpolate(min(l.length,l.project(P)+.03));d=dist(Q) or dist(P) or dist(P.buffer(.02).representative_point())
        if not d or c.length<.35 and not C.contains(Point(b[:2])):continue
        ta,tb=[datetime.datetime.fromisoformat(v[3]) for v in(a,b)];wi=a[2]+((b[2] or a[2])-a[2])*u
        if wi<28:continue
        if d.split('-')[1] in SEA and(not got or wi>got[2]):got=[d,(ta+(tb-ta)*u+datetime.timedelta(hours=5.5)).date().isoformat(),round(wi)]
    new.append(got)
print(len(new),len(O['storm']));assert len(new)==len(O['storm']);ch=0
for s,g in zip(O['storm'],new):
    if s[4]!=g:
        ch+=1
        if s[3]>=80 or not(s[4] and g):print(' ',s[0] or '(no name)',s[1],s[3],'was',s[4],'now',g)
    s[4]=g
print('changed',ch,'came ashore',sum(1 for g in new if g))
print([(s[0],s[1],s[4]) for s in O['storm'] if s[3]>=90 and s[4]]);json.dump(O,open(W+'data/nature.json','w'),ensure_ascii=False,separators=(',',':'))
