# Nabadwip (wb-84) belongs to Ranaghat (13), Krishnanagar Dakshin (wb-85) to Krishnanagar (12): outlines, census parts, old borders, cubes
import json,gzip,struct,collections,sys,math
import numpy as np
from shapely.geometry import Polygon,Point
from shapely import contains_xy
from shapely.validation import explain_validity
W=len(sys.argv)>1 and sys.argv[1]=='write'
R='./'
rd=lambda f:json.load(open(R+f,encoding='utf-8'));raw=lambda f:open(R+f,encoding='utf-8').read()
def wr(f,J,old):
    ae=any(ord(c)>127 for c in old);s=json.dumps(J,separators=(',',':') if '": ' not in old[:3000] else (', ',': '),ensure_ascii=not ae)
    if W:open(R+f,'w',encoding='utf-8').write(s)
    return s
# the packing of arcs is the site's own; only references to arcs change
sys.path.insert(0,R+'tools/shared')
old=raw('data/seats.json');S=json.loads(old);assert wr.__name__ and json.dumps(S,separators=(',',':'),ensure_ascii=False)==old or print('writes differently',len(old),len(json.dumps(S,separators=(',',':'),ensure_ascii=False)))
AC={g['properties']['i']:g for g in S['objects']['ac']['geometries']};PC={g['properties']['i']:g for g in S['objects']['pc']['geometries']}
rings=lambda g:[r for q in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]) for r in q]
def border(m):
    c=collections.Counter();d={}
    for i in m:
        for r in rings(AC[i]):
            for a in r:k=a if a>=0 else ~a;c[k]+=1;d[k]=a
    return {d[k] for k in c if c[k]==1}
mem=lambda no:[i for i in AC if i.startswith('wb-') and AC[i]['properties']['c']==no]
same=[no for no in range(1,43) if {a if a>=0 else ~a for a in border(mem(no))}=={a if a>=0 else ~a for r in rings(PC[f'wb-ls-{no}']) for a in r}];print('outline found again from the parts for',len(same),'of 42 seats, missing',set(range(1,43))-set(same))
json.dump([S['arcs'][:0]],open('/dev/null','w'))
sys.path.insert(0,R+'tools/seats');import pkarc
T=pkarc.load(R+'data/seats.json');tr=T.get('transform')
def line(k):
    a=np.array(T['arcs'][k],float)
    if tr:a=np.cumsum(a,0)*tr['scale']+tr['translate']
    return a
C={}
def co(a):
    k=a if a>=0 else ~a
    if k not in C:C[k]=line(k)
    return C[k] if a>=0 else C[k][::-1]
key=lambda p:(round(p[0],7),round(p[1],7))
def chain(B):
    B=set(B);out=[]
    st=collections.defaultdict(list)
    for a in B:st[key(co(a)[0])].append(a)
    while B:
        a=min(B,key=lambda z:z if z>=0 else ~z);r=[a];B.discard(a);s=key(co(a)[0]);e=key(co(a)[-1])
        while e!=s:
            nx=[b for b in st[e] if b in B];assert nx,('open ring',r)
            if len(nx)>1:# at a knot: turn so that the ring stays simple
                p=co(r[-1]);d=p[-1]-p[-2];ang=lambda b:(math.atan2(*(co(b)[1]-co(b)[0])[::-1])-math.atan2(d[1],d[0])+math.pi)%(2*math.pi)
                nx.sort(key=ang)
            b=nx[0];r.append(b);B.discard(b);e=key(co(b)[-1])
        out.append(r)
    return out
ringco=lambda r:np.vstack([co(a)[(n>0):] for n,a in enumerate(r)])
def shape(rs):
    P=[(Polygon(ringco(r)),r) for r in rs];P.sort(key=lambda q:-q[0].area);O=[]
    for p,r in P:
        h=next((o for o in O if o[0].contains(p.representative_point())),None)
        if h:h[1].append(r)
        else:O.append((p,[r]))
    return [o[1] for o in O]
poly=lambda g:[Polygon(ringco(q[0]),[ringco(r) for r in q[1:]]) for q in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])]
area=lambda g:sum(p.area for p in poly(g))
# trial on all 42: same area as the outline on the site
bad=[]
for no in range(1,43):
    n=shape(chain(border(mem(no))));a=area(PC[f'wb-ls-{no}']);b=area(dict(type='MultiPolygon',arcs=n))
    if abs(a-b)>1e-9 or len(n)!=len(PC[f'wb-ls-{no}']['arcs'] if PC[f'wb-ls-{no}']['type']=='MultiPolygon' else [0]):bad.append((no,a,b,len(n)))
print('trial, outlines that differ:',bad)
seatpoly={i:poly(AC[i]) for i in('wb-84','wb-85')};before={k:PC[k]['arcs'] for k in('wb-ls-12','wb-ls-13')}
assert AC['wb-84']['properties']['c']==12 and AC['wb-85']['properties']['c']==13
AC['wb-84']['properties']['c']=13;AC['wb-85']['properties']['c']=12
for no in(12,13):
    g=PC[f'wb-ls-{no}'];n=shape(chain(border(mem(no))));a0=area(g);val0=[explain_validity(p) for p in poly(g)];typ=g['type'];g['type']='MultiPolygon' if typ=='MultiPolygon' or len(n)>1 else 'Polygon';g['arcs']=n if g['type']=='MultiPolygon' else n[0]
    print(no,'area',round(a0*12300),'->',round(area(g)*12300),'parts',len(n),'valid before',val0,'now',[explain_validity(p) for p in poly(g)],'sum of members',round(sum(area(AC[i]) for i in mem(no))*12300))
# census parts
ow=raw('c/ls.json');L=json.loads(ow);V=json.load(open(R+'c/wb.json'));wi={i:k for k,i in enumerate(V['i'])};li={i:k for k,i in enumerate(L['i'])};F=json.load(open('work/b14/lsf.json'))
hrk=('+wt','+jd','+lp','+pm','+ay','+nt','+sg');k84,k85=wi['wb-84'],wi['wb-85'];k12,k13=li['wb-ls-12'],li['wb-ls-13'];chg={}
O={a:(L['v'][a][k12],L['v'][a][k13]) for a in L['v']};new={}
summed=[a for a in L['v'] if a in V['v'] and F.get(a)=='sum']
for a in summed:
    x,y=V['v'][a][k84],V['v'][a][k85];new[a]=(O[a][0]-x+y,O[a][1]-y+x)
for a in L['v']:
    if a in new:continue
    if a not in V['v'] or min(O[a])<0:print('left as it is',a,O[a]) if min(O[a])>=0 else 0;continue
    w='hr' if a in hrk else F[a];x,y=V['v'][a][k84],V['v'][a][k85];wx,wy=V['v'][w][k84],V['v'][w][k85];W0,W1=O[w]
    if x is None or x<0:wx=0;x=0
    if y is None or y<0:wy=0;y=0
    new[a]=(round((O[a][0]*W0-x*wx+y*wy)/(W0-wx+wy)),round((O[a][1]*W1-y*wy+x*wx)/(W1-wy+wx)))
for a,(p,q) in new.items():L['v'][a][k12]=p;L['v'][a][k13]=q
sh=lambda a:(O[a],new[a]);print({a:sh(a) for a in('p','sc','_tap','+wt','+jd','+wf','+ne','cv','l23','+pd','=net') if a in new})
# the figures on the outlines
pw=[PC[f'wb-ls-{n}']['properties'] for n in range(1,43)];avg=sum(p['p'] for p in pw)/42
for no,j in((12,0),(13,1)):
    g=PC[f'wb-ls-{no}']['properties'];o=dict(g);N={a:new[a][j] for a in new};P=N['p']
    n=dict(p=P,s=round(100*N['sc']/P,1),b=round(100*N['st']/P,1),l=round(100*(N['ml']+N['fl'])/(P-N['m6']-N['f6']),1),u=round(100*N['up']/P,1),x=round(1000*N['f']/(P-N['f'])),v=round((P/2173241-1)*100))
    M=[AC[i]['properties'] for i in mem(no)];assert sum(m['p'] for m in M)==P,(sum(m['p'] for m in M),P)
    w=lambda k:round(sum(m[k]*m['p'] for m in M)/P,1);print(no,{k:(o[k],n[k]) for k in n},'check from the seats',w('s'),w('b'),w('l'),w('u'),w('x'));g.update(n)
wr('data/seats.json',S,old);wr('c/ls.json',L,ow)
# old borders: shares between today's and the former Lok Sabha seats
of=raw('data/old/wb.json');Q=json.loads(of);X=[Q['x'][i:i+4] for i in range(0,len(Q['x']),4)];Y=[Q['y'][i:i+4] for i in range(0,len(Q['y']),4)];oc={g['properties']['i']:(g['properties']['c'],g['properties'].get('p',0)) for g in Q['objects']['o']['geometries']};pp={i:AC[i]['properties'].get('p',0) for i in AC}
opl={c:sum(p for a,(d,p) in oc.items() if d==c) for c in {c for c,_ in oc.values()}}
def shares(no,cc):
    s=collections.Counter()
    for a,b,u,v in X:
        if cc(a)==no:s[oc[b][0]]+=pp[f'wb-{a}']*u/100
    t=sum(pp[f'wb-{a}'] for a in {a for a,*_ in X} if cc(a)==no);return [[no,c,round(100*n/t),round(100*n/opl[c])] for c,n in s.most_common() if n/t>=.05 or n/opl[c]>=.05]
was=lambda a:{84:12,85:13}.get(a,AC[f'wb-{a}']['properties']['c']);now=lambda a:AC[f'wb-{a}']['properties']['c']
for no in(11,12,13,14):print('old borders',no,'on the site',[y for y in Y if y[0]==no],'same way before',shares(no,was),'now',shares(no,now))
Z=[]
for y in Y:
    if y[0] in(12,13):
        if not any(z[0]==y[0] for z in Z):Z+=shares(y[0],now)
    else:Z.append(y)
Q['y']=[v for z in Z for v in z];wr('data/old/wb.json',Q,of)
# cubes of the first page
b=gzip.decompress(open(R+'data/cube.bin','rb').read());n=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+n]);N=h['n'];o=4+n+4*N
K=np.frombuffer(b,'<u2',N,o);pcx=np.frombuffer(b,'<u2',N,o+4*N).copy();idx={q[1]:i for i,q in enumerate(h['ls'])};r=math.pi/180;sc=1000/((97.6-68)*r);my=lambda y:math.log(math.tan(math.pi/4+y*r/2));px=lambda l:np.column_stack([(l[:,0]-68)*r*sc,[(my(37.3)-my(v))*sc for v in l[:,1]]])
P2={i:[Polygon(px(np.array(p.exterior.coords))) for p in q] for i,q in seatpoly.items()};ch=0
for c in range(N):
    if pcx[c] not in(idx['wb-ls-12'],idx['wb-ls-13']):continue
    x,y=(int(K[c])%h['x']+.5)*h['s'],(int(K[c])//h['x']+.5)*h['s']
    for i,to in(('wb-84','wb-ls-13'),('wb-85','wb-ls-12')):
        if any(p.contains(Point(x,y)) for p in P2[i]) and pcx[c]!=idx[to]:pcx[c]=idx[to];ch+=1
print('cubes of the two seats',(np.isin(pcx,[idx['wb-ls-12'],idx['wb-ls-13']])).sum(),'changed',ch)
if W and ch:
    b2=b[:o+4*N]+pcx.astype('<u2').tobytes()+b[o+6*N:];assert len(b2)==len(b);open(R+'data/cube.bin','wb').write(gzip.compress(b2,9,mtime=0))
