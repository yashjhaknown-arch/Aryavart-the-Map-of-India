# Bhadrachalam town (place 579086, 50,087 people) goes from Andhra Pradesh to Telangana in the seat map, the district map and both village files.
# Also: census totals of the states in meta.json, the quick figures of all seats, average village size of the districts.
import sys,json,os,numpy as np,shapely,struct,gzip,pickle
B='./';sys.path.insert(0,B);sys.argv=['x',B[:-1],'x']
from vf import *
import pk
from pkarc import pack,unpack
O=B+'bh/';IN=B+'bak14b/';W=lambda f,t:open(O+f,'w',encoding='utf8').write(json.dumps(t,ensure_ascii=False,separators=(',',':')))
CEN=pk.load(B+'au/census.json');I={k:i for i,k in enumerate(CEN['i'])};V=CEN['v'];OLD=pk.load(IN+'data/census.json')['v']
land=[(80.90066,17.64867),None,(80.90875,17.67263),(80.90965,17.68329),(80.90096,17.68846)]
def getp(t,A,k):s=np.array(t['transform']['scale']);r=np.array(t['transform']['translate']);return np.cumsum(np.array(A[k],float),0)*s+r
def putp(t,P):
    s=np.array(t['transform']['scale']);r=np.array(t['transform']['translate']);q=np.rint((np.array(P)-r)/s).astype(int);k=np.r_[True,(np.diff(q,axis=0)!=0).any(1)];q=q[k];return [q[0].tolist()]+np.diff(q,axis=0).tolist()
# ---- the town in Andhra's village file
K=json.load(open(IN+'d/0.json'));J,A,bits=rd(K[3]);n=J['n'];X=1982;assert J['N'][X]=='Bhadrachalam'
def geo(J,A):
    al,ax,ay,px,py,G,R=A[:7];arcs=[];k=x=y=0
    for i,m in enumerate(al):x+=ax[i];y+=ay[i];a=[[x,y]]+[[px[k+j],py[k+j]] for j in range(m-1)];k+=m-1;arcs.append(np.cumsum(np.array(a,float),0)*np.array(J['sc'])+np.array(J['tr']))
    ref=np.cumsum(R);g=r=0;F=[]
    for i in range(len(J['N'])):
        c=G[g];g+=1;P=[]
        for _ in range(c):
            m=G[g];g+=1;Q=[]
            for _ in range(m):q=G[g];g+=1;Q.append(ref[r:r+q].tolist());r+=q
            P.append(Q)
        F.append(P)
    assert g==len(G) and r==len(R);return arcs,F
def geoput(F):
    g=[];r=[]
    for P in F:
        g.append(len(P))
        for Q in P:
            g.append(len(Q))
            for q in Q:g.append(len(q));r+=q
    return np.array(g,np.int64),np.diff(np.array([0]+r,np.int64))
arcs,F=geo(J,A);at=lambda a:arcs[a] if a>=0 else arcs[~a][::-1];T=F[X][0][0];ring=np.vstack([at(a) if i==0 else at(a)[1:] for i,a in enumerate(T)]);poly=shapely.Polygon(ring);river=arcs[5824]
side=[a for a in T if a!=5824];assert T[2]==5824                     # -5783,-5824(land) then the river then -5820,-5786
landside=np.vstack([at(T[3]),at(T[4])[1:],at(T[0])[1:],at(T[1])[1:]]);print('land side from',landside[0].round(5),'to',landside[-1].round(5),'river',river[0].round(5),river[-1].round(5));land=landside[::-1]   # S .. N
# ---- 1 the seat map
t=json.load(open(IN+'data/seats.json'));A1=unpack(t['arcs']);g={(o,x['properties'].get('i') or x['properties'].get('zz')):x for o in t['objects'] for x in t['objects'][o]['geometries']}
P=getp(t,A1,193);S5=P[5];m=[q for q in land.tolist()];d=np.hypot(*(np.array(m)-S5).T);m=m[:-1]                    # without the corner N, which lies west of the drawn river
newT=[P[0].tolist()]+m+[S5.tolist()];a=len(A1);A1.append(putp(t,P[:6]));A1.append(putp(t,newT));A1[193]=putp(t,P[5:]);town,L=a,a+1
def rep(ob,id,new,rev):
    k=0
    def one(r):
        nonlocal k;o=[]
        for x in r:
            if x==193:o+=new;k+=1
            elif x==~193:o+=rev;k+=1
            else:o.append(x)
        return o
    x=g[ob,id];x['arcs']=[one(r) for r in x['arcs']] if x['type']=='Polygon' else [[one(r) for r in p] for p in x['arcs']];assert k==1,(ob,id,k)
rep('ac','ap-53',[L,193],None);rep('ac','ts-110',None,[~193,~town])
rep('pc','ap-ls-1',[L,193],None);rep('pc','ts-ls-16',None,[~193,~L]);rep('st','ap',[L,193],None);rep('st','ts',None,[~193,~L])
for o in t['objects']:
    for x in t['objects'][o]['geometries']:
        s=json.dumps(x['arcs']);import re
        if re.search(r'(?<![\d-])193(?!\d)|-194(?!\d)',s):assert (x['properties'].get('i') or x['properties'].get('zz')) in('ap-53','ts-110','ap-ls-1','ts-ls-16','ap','ts'),x['properties']
x=g['ac','ts-119'];assert x['type']=='Polygon';x['type']='MultiPolygon';ar=lambda P:float(np.sum(P[:-1,0]*P[1:,1]-P[1:,0]*P[:-1,1])/2)
gp=lambda ks:np.vstack([getp(t,A1,k) if k>=0 else getp(t,A1,~k)[::-1] for k in ks]);r1=x['arcs'][0];new=[town,~L]
if ar(gp(new))*ar(gp(r1))<0:new=[L,~town]
x['arcs']=[x['arcs'],[new]];tp=shapely.Polygon(gp(new));print('town on the seat map',round(tp.area*11600,1),'sq km (village file',round(poly.area*11600,1),') valid',tp.is_valid)
# the seats' quick figures from the corrected census
n1=0
AV={};me=json.load(open(IN+'data/meta.json'))
for k in('states','ls'):
    for b in me[k]:
        b['pop']=V['p'][I['s-'+b['c']]];b['avg']=round(b['pop']/b['seats']);AV[('ac','pc')[k=='ls'],b['c']]=b['avg']
W('data/meta.json',me);dv=[]
for o in('ac','pc'):
    for x in t['objects'][o]['geometries']:
        q=x['properties'];i=I[q['i']]
        if not OLD['fb'][i] and q.get('p'):
            v={c:V[c][i] for c in('p','up','sc','st','ml','fl','m6','f6','f')}
            q['u']=round(100*v['up']/v['p'],1)
            if V['p'][i]!=OLD['p'][i] and q['i'] in('ap-53','ts-119','ap-ls-1','ts-ls-16'):
                q.update(p=v['p'],s=round(100*v['sc']/v['p'],1),b=round(100*v['st']/v['p'],1),l=round(100*(v['ml']+v['fl'])/(v['p']-v['m6']-v['f6']),1),x=round(1000*v['f']/(v['p']-v['f'])));n1+=1
        if q.get('p') and 'v' in q:
            w=round(100*(q['p']/AV[o,q['i'][:2]]-1));dv.append(abs(w-q['v']));q['v']=w
print('seats changed',n1,'| people against the state average: changed in',sum(d>0 for d in dv),'of',len(dv),'largest',max(dv))
t['arcs']=pack(A1);W('data/seats.json',t)
# ---- 2 the district map
t=json.load(open(IN+'data/local.json'));A2=unpack(t['arcs']);P=getp(t,A2,1114);N=land[-1];a_,b_=P[12],P[13];f=np.clip(np.dot(N-a_,b_-a_)/np.dot(b_-a_,b_-a_),0,1);N1=a_+f*(b_-a_)
A2[1114]=putp(t,P[:13].tolist()+[N1.tolist()]+land[::-1][1:-1].tolist()+[P[15].tolist()]);t['arcs']=pack(A2);LP={x['properties']['i']:x['properties'] for x in t['objects']['d']['geometries']}
old=sum(LP[k].get('av')==round(OLD['rp'][I[k]]/OLD['nv'][I[k]]) for k in LP if k in I and OLD['nv'][I[k]]);print('average village size: same rule in',old,'of',len(LP),[(k,LP[k].get('av'),round(OLD['rp'][I[k]]/OLD['nv'][I[k]])) for k in LP if k in I and OLD['nv'][I[k]] and LP[k].get('av')!=round(OLD['rp'][I[k]]/OLD['nv'][I[k]])][:12])
ap,ts=LP['d-ap-alluri-sitharama-raju'],LP['d-ts-bhadradri-kothagudem'];ap['v']-=1;ts['v']+=1;ap['g']-=1;ts['g']+=1;c1=0
for k in LP:
    i=I.get(k)
    if i is None or not V['nv'][i] or not LP[k].get('av'):continue
    a=round(V['rp'][i]/V['nv'][i]);c1+=a!=LP[k]['av'];LP[k]['av']=a
print('changed in',c1);W('data/local.json',t)
# ---- 3 the two village files
K2=json.load(open(IN+'d/37.json'));J2,B2,bit2=rd(K2[19]);n2=J2['n'];ar2,F2=geo(J2,B2);sc=np.array(J2['sc']);tr=np.array(J2['tr'])
i432=int(np.argmin(np.hypot(*(ar2[432]-river[-1]).T)));i439=int(np.argmin(np.hypot(*(ar2[439]-river[0]).T)));print('split at',i432,i439,'gap in metres',[round(float(111000*np.hypot(*(a-b)))) for a,b in((ar2[432][i432],river[-1]),(ar2[439][i439],river[0]))]);assert i432==1 and i439==2
own=len(ar2);ar2+=[ar2[432][:2],ar2[432][1:],ar2[439][:3],ar2[439][2:]];sub={432:[own,own+1],439:[own+2,own+3]}
def sp(r):
    o=[]
    for x in r:
        u=x if x>=0 else ~x
        if u in sub:o+=sub[u] if x>=0 else [~sub[u][1],~sub[u][0]]
        else:o.append(x)
    return o
F2=[[[sp(r) for r in Q] for Q in P] for P in F2]
ar2.append(np.vstack([ar2[439][2],land[1:-1],ar2[432][1]]))   # from the south corner round the town by land
rg=[own+1,435,own+2,own+4];chk=np.vstack([ar2[k] for k in rg]);pt=shapely.Polygon(chk);print('town in the new file',round(pt.area*11600,2),'valid',pt.is_valid,'overlap with the old',round(pt.intersection(poly).area/poly.area,3))
F2.append([[rg]]);al=[];ax=[];ay=[];px=[];py=[];X0=Y0=0
for a in ar2:
    q=np.rint((a-tr)/sc).astype(np.int64);al.append(len(q));ax.append(q[0,0]-X0);ay.append(q[0,1]-Y0);X0,Y0=q[0];dq=np.diff(q,axis=0);px+=dq[:,0].tolist();py+=dq[:,1].tolist()
g2,r2=geoput(F2);C2=[np.array(z,np.int64) for z in(al,ax,ay,px,py)]+[g2,r2]+list(B2[7:12])
tn1,tn2=J['d']['tn'],J2['d']['tn'];lab='p tp hh f m6 f6 sc st ml fl wm wf mw cl al hi p01 area sown irr fo pw km tn'.split()
for j,c in enumerate(lab):
    v=int(A[12+j][X])
    if c=='tn' and v>=0:
        z=tn1[v]
        if z not in tn2:tn2.append(z)
        v=tn2.index(z)
    C2.append(np.append(B2[12+j],v))
J2['N'].append('Bhadrachalam');J2['n']=n2+1;cg=J['G'][X];co=J['d']['g'][cg];assert co[0]=='Bhadrachalam' and sum(q==cg for q in J['G'])==1;J2['d']['b'].append('Bhadrachalam');co=list(co);co[2]=len(J2['d']['b'])-1;J2['d']['g'].append(co);J2['G'].append(len(J2['d']['g'])-1)
assert (n2+7)//8==(n2+8)//8 and len(bit2)==J2['nf']*((n2+7)//8);K2[19]=wr(J2,C2,bit2);J3,A3,b3=rd(K2[19]);assert b3==bit2 and J3['N'][-1]=='Bhadrachalam' and all((a==b).all() for a,b in zip(A3,C2));W('d/37.json',K2)
print('blocks',J2['d']['b'][-2:],'council',J2['d']['g'][-1],'nearest town',tn2[int(C2[-1][-1])],'km',int(C2[-2][-1]))
# Andhra's file: the outline, the people and the council go
F[X]=[];g1,r1=geoput(F);A[5],A[6]=g1,r1
for j in range(12,36):A[j][X]=0
J['N'][X]='Nan';J['G']=[-1 if q==cg else q-(q>cg) for q in J['G']];J['d']['g'].pop(cg);bl=J['d']['b'].index('Bhadrachalam');assert not any(q[2]==bl for q in J['d']['g']);J['d']['b'].pop(bl)
for q in J['d']['g']:
    if q[2]>bl:q[2]-=1
K[3]=wr(J,A,bits);rd(K[3]);W('d/0.json',K)
# ---- 4 the later facts of both
def er(s):z=gzip.decompress(unb(s));h=struct.unpack('<I',z[:4])[0];return json.loads(z[4:4+h]),z[4+h:]
def ew(h,b):j=json.dumps(h,separators=(',',':'),ensure_ascii=False).encode();return b64(gzip.compress(struct.pack('<I',len(j))+j+b,9,mtime=0))
def parts(h,b):
    n,g=h['n'],h['g'];k=(n+7)//8;ok=np.unpackbits(np.frombuffer(b[:k],np.uint8))[:n];m=int(ok.sum());o=k+7*m+16*((m+7)//8);L=[np.frombuffer(b[o+i*n:o+(i+1)*n],np.uint8) for i in range(3)];S=np.frombuffer(b[o+3*n:],np.uint8).reshape(10,g);return ok,b[k:o],L,S
Q=json.load(open(IN+'e/0.json'));h,b=er(Q[3]);ok,mid,L,Sx=parts(h,b);assert not ok[X];lt=[int(l[X]) for l in L];sc_=Sx[:,cg].copy();h['g']-=1;print('lights',lt,'scores of the council',sc_.tolist())
L=[l.copy() for l in L];L[0][X]=0;L[1][X]=L[2][X]=255;Q[3]=ew(h,np.packbits(ok).tobytes()+mid+b''.join(l.tobytes() for l in L)+np.delete(Sx,cg,1).tobytes());W('e/0.json',Q)
Q=json.load(open(IN+'e/3.json'));h,b=er(Q[79]);ok,mid,L,Sx=parts(h,b);h['n']+=1;h['g']+=1;Q[79]=ew(h,np.packbits(np.append(ok,0)).tobytes()+mid+b''.join(np.append(l,v).astype(np.uint8).tobytes() for l,v in zip(L,lt))+np.hstack([Sx,sc_[:,None]]).tobytes());W('e/3.json',Q)
for f,i in((0,3),(3,79)):h,b=er(json.load(open(O+f'e/{f}.json'))[i]);n=h['n'];ok=np.unpackbits(np.frombuffer(b[:(n+7)//8],np.uint8))[:n];m=int(ok.sum());assert len(b)==(n+7)//8+7*m+16*((m+7)//8)+3*n+10*h['g'],(f,len(b))
k13=pickle.load(open(B+'out/key13.pkl','rb'));print(type(k13['ap-alluri-sitharama-raju'][0]));a=k13['ap-alluri-sitharama-raju'];b=k13['ts-bhadradri-kothagudem'];assert a[0][X]=='579086'
l=list(a[0]);l[X]='';k13['ap-alluri-sitharama-raju']=(l,)+tuple(a[1:]);k13['ts-bhadradri-kothagudem']=(list(b[0])+['579086'],)+tuple(b[1:]);pickle.dump(k13,open(B+'out/key15.pkl','wb'))
print({f:(os.path.getsize(IN+f),os.path.getsize(O+f)) for f in('d/0.json','d/37.json','e/0.json','e/3.json','data/seats.json','data/local.json','data/meta.json')})
