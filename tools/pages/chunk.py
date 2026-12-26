#!/usr/bin/env python3
"""Cuts the data of the site into small pieces. Reads the old site, writes the new files. No figure is changed.
   python3 chunk.py OLD NEW step      step: d (districts), r (streets), s (outlines), c (census)"""
import json,gzip,sys,os,math,struct,hashlib
from multiprocessing import Pool
sys.path.insert(0,'.')
import pk
OLD,NEW,STEP=sys.argv[1:4]
def out(p,b):
    p=f'{NEW}/{p}';os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb' if isinstance(b,bytes) else 'w').write(b)
dump=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False)

# ---- borders: packed text <-> points on the grid ----
CH=[chr(c) for c in range(33,127) if c not in(34,60,92)];IX={c:i for i,c in enumerate(CH)}
def enc(v):
    v=-2*v-1 if v<0 else 2*v
    if v<70:return CH[v]
    if v<1890:q,r=divmod(v-70,91);return CH[70+q]+CH[r]
    v-=1890;assert v<91**3;return CH[90]+CH[v//8281]+CH[v//91%91]+CH[v%91]
def unpack(s):
    A=[];p=0;X=Y=0
    def g():
        nonlocal p
        v=IX[s[p]];p+=1
        if v==90:v=1890+(IX[s[p]]*91+IX[s[p+1]])*91+IX[s[p+2]];p+=3
        elif v>69:v=70+(v-70)*91+IX[s[p]];p+=1
        return -(v+1)//2 if v&1 else v//2
    while p<len(s):
        a=[];x=y=0
        for i in range(g()):
            u=g();w=g()
            if not i:u+=X;w+=Y
            x+=u;y+=w;a.append((x,y))
        X,Y=x,y;A.append(a)
    return A
def pack(A):
    o=[];X=Y=0
    for a in A:
        o.append(enc(len(a)))
        for x,y in a:o.append(enc(x-X));o.append(enc(y-Y));X,Y=x,y
    return''.join(o)
R=math.pi/180;my=lambda y:math.log(math.tan(math.pi/4+y*R/2));SC=1000/((97.6-68)*R);Y0=my(37.3)
def thin(a,S,T,tol):
    """the points the raised map keeps (Relief.thinG), found the same way"""
    n=len(a)
    if n<3:return a
    P=[((x*S[0]+T[0]-68)*R*SC,(Y0-my(y*S[1]+T[1]))*SC) for x,y in a];keep=[0]*n;keep[0]=keep[-1]=1;st=[(0,n-1)];ring=a[0]==a[-1]
    if ring:
        m=max(range(1,n-1),key=lambda i:((P[i][0]-P[0][0])**2+(P[i][1]-P[0][1])**2,-i))
        if P[m]==P[0]:return a
        keep[m]=1;st=[(0,m),(m,n-1)]
    def far(i,j):
        ax,ay=P[i];dx=P[j][0]-ax;dy=P[j][1]-ay;l=dx*dx+dy*dy;b=-1;m=0
        for q in range(i+1,j):
            ex=P[q][0]-ax;ey=P[q][1]-ay;u=max(0,min(1,(ex*dx+ey*dy)/l)) if l else 0;ex-=u*dx;ey-=u*dy;e=ex*ex+ey*ey
            if e>b:b=e;m=q
        return b,m
    while st:
        i,j=st.pop();b,m=far(i,j)
        if m and b>tol*tol:keep[m]=1;st+=[(i,m),(m,j)]
    if ring and sum(keep)<4:# a very small island keeps one more corner, so that it still has a face
        m=keep.index(1,1);c=max((far(0,m),far(m,n-1)));keep[c[1]]=1
    return[p for p,k in zip(a,keep) if k]
F=4
def light(j):
    a,S,T=j;K=thin(a,S,T,.17);o=[]
    for x,y in K:
        q=((2*x+F)//(2*F),(2*y+F)//(2*F))
        if not o or o[-1]!=q:o.append(q)
    if len(o)<2:o=[o[0],o[0]]
    return o
def arcsin(g):
    s=set()
    def w(a):
        for x in a:
            if isinstance(x,list):w(x)
            else:s.add(~x if x<0 else x)
    w(g.get('arcs') or []);return s
def topo(name,sets,state,folder,drop=()):
    t=json.load(open(f'{OLD}/data/{name}.json'));A=unpack(t['arcs']);assert pack(A)==t['arcs'];S=t['transform']['scale'];T=t['transform']['translate']
    with Pool() as p:L=p.map(light,[(a,S,T) for a in A],200)
    by={}
    for k in sets:
        for g in t['objects'][k]['geometries']:by.setdefault(state(k,g['properties']),set()).update(arcsin(g))
    used=set().union(*by.values());print(name,'borders',len(A),'in use',len(used),'points',sum(map(len,A)),'->',sum(map(len,L)))
    for s,I in by.items():
        I=sorted(I);d=[I[0]]+[b-a for a,b in zip(I,I[1:])];out(f'{folder}/{s}.json',dump({'i':d,'arcs':pack([A[i] for i in I])}))
    for o in t['objects'].values():
        for g in o['geometries']:
            for k in drop:g['properties'].pop(k,None)
    t['arcs']=pack(L);t['fine']=t['transform'];t['transform']={'scale':[S[0]*F,S[1]*F],'translate':T};out(f'data/{name}.json',dump(t))
    z=lambda p:len(gzip.compress(open(p,'rb').read(),9))//1000
    print('  first file',z(f'{OLD}/data/{name}.json'),'->',z(f'{NEW}/data/{name}.json'),'KB; in full by state',{s:z(f'{NEW}/{folder}/{s}.json') for s in sorted(by)})

def dist(j):
    f,L=j;d=json.load(open(f'{OLD}/d/{f}.json'));E={};r=[]
    for i,k,e in L:
        b=pk.dec(d[k]);x=b''
        if e:
            E.setdefault(e[0],json.load(open(f'{OLD}/e/{e[0]}.json')) if e[0] not in E else 0);x=pk.dec(E[e[0]][e[1]])
        r.append((i[2:],hashlib.sha256(b+b'|'+x).hexdigest(),b,x))
    return r
def road(f):
    return f,[pk.dec(s) if s else b'' for s in json.load(open(f'{OLD}/r/{f}.json'))]
def var(v):
    o=bytearray()
    while v>127:o.append(v&127|128);v>>=7
    o.append(v);return bytes(o)

if __name__=='__main__':
    if STEP=='d':
        g=list(json.load(open(f'{OLD}/data/local.json'))['objects'].values())[0]['geometries'];by={}
        for x in g:
            p=x['properties'];by.setdefault(p['f'][0],[]).append((p['i'],p['f'][1],p.get('e')))
        with Pool() as p:A=[y for r in p.imap_unordered(dist,sorted(by.items())) for y in r]
        A.sort();tag=hashlib.sha256(''.join(a[0]+a[1] for a in A).encode()).digest()[:4]
        for n,h,b,x in A:out(f'd/{n}.bin',tag+struct.pack('<I',len(b))+b+x)
        S=sorted(len(b)+len(x)+8 for _,_,b,x in A);print('districts',len(A),'stamp',tag.hex(),'MB',round(sum(S)/1e6,1),'KB: middle',S[len(S)//2]//1000,'largest',S[-1]//1000,'without later figures',sum(not x for *_,x in A))
    if STEP=='r':
        rd=json.load(open(f'{OLD}/data/roads.json'))
        with Pool() as p:B=dict(p.imap_unordered(road,sorted({v[0] for v in rd.values()})))
        P=[];cur=b'';cnt=[];n=0;ix=bytearray();last=0;h=hashlib.sha256();c=0
        for k in sorted(map(int,rd)):
            f,i=rd[str(k)];b=B[f][i];assert b[:2]==b'\x1f\x8b'
            if cur and len(cur)+len(b)>1_200_000:P.append(cur);cnt.append(c);cur=b'';c=0
            cur+=b;c+=1;ix+=var(k-last)+var(len(b));last=k;h.update(b)
        P.append(cur);cnt.append(c)
        for i,b in enumerate(P):out(f'r/{i}.bin',b)
        out('data/cells.bin',gzip.compress(var(len(P))+b''.join(map(var,cnt))+bytes(ix),9,mtime=0));print('squares',len(rd),'packs',len(P),'MB',round(sum(map(len,P))/1e6,1),'stamp',h.hexdigest()[:8],'index KB',os.path.getsize(f'{NEW}/data/cells.bin')//1000)
    if STEP=='s':
        topo('seats',['ac','pc','st'],lambda k,p:p['zz'] if k=='st' else p['i'].split('-')[0],'s')
        n=list(json.load(open(f'{OLD}/data/local.json'))['objects'])[0];topo('local',[n],lambda k,p:p['i'].split('-')[1],'n',('f','e'))
    if STEP=='c':
        rd=lambda f:json.loads(gzip.decompress(pk.dec(json.load(open(f'{OLD}/data/{f}.json'))[0])))
        a,b=rd('census'),rd('since');assert a['i']==b['i'];V={**a['v'],**b['v']};print('rows',len(a['i']),'columns',len(V),'in both',len(set(a['v'])&set(b['v'])),'other keys',[k for k in a if k not in'iv'],[k for k in b if k not in'iv'])
        part=lambda i:'in' if i=='in' or i[:2] in('s-','d-') else'ls' if i.split('-')[1]=='ls' else i.split('-')[0];by={}
        for n,i in enumerate(a['i']):by.setdefault(part(i),[]).append(n)
        P={k:{'i':[a['i'][n] for n in N],'v':{c:[v[n] for n in N] for c,v in V.items()}} for k,N in by.items()}
        for n,i in enumerate(P['ls']['i']):          # a state's part also holds its Lok Sabha seats, so that the page of a seat needs one small part
            p=P.setdefault(i.split('-')[0],{'i':[],'v':{c:[] for c in V}});p['i'].append(i)
            for c in V:p['v'][c].append(P['ls']['v'][c][n])
        for k,p in P.items():out(f'c/{k}.json',dump(p))
        z=lambda p:len(gzip.compress(open(p,'rb').read(),9))//1000;print({k:(len(N),z(f'{NEW}/c/{k}.json')) for k,N in sorted(by.items())})
