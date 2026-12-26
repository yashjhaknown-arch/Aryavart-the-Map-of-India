# packs the PIN list for the page -> data/pins.json
import json,re,collections,pickle,gzip,os,numpy as np,shapely,sys
B='./';S='./site/data/';sys.path.insert(0,B);import pk
P=json.load(open(B+'out12/pins.json'));t=json.load(open(B+'re13/data/local.plain.json'));sc=np.array(t['transform']['scale']);tr=np.array(t['transform']['translate']);A=[np.cumsum(np.array(a),0)*sc+tr for a in t['arcs']]
def poly(g,A):
    ring=lambda r:np.vstack([A[i] if i>=0 else A[~i][::-1] for i in r]);return shapely.make_valid(shapely.multipolygons([shapely.Polygon(ring(p[0]),[ring(h) for h in p[1:]]) for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])]))
D=t['objects']['d']['geometries'];ds=[g['properties']['i'][2:] for g in D];DG=np.array([poly(g,A) for g in D],object);bs=collections.defaultdict(list)
for i,s in enumerate(ds):bs[s[:2]].append(i)
G,pr=pickle.load(open(B+'out12/acgeo.pkl','rb'));sb=collections.defaultdict(list)
for j,p in enumerate(pr):sb[p['i'].split('-')[0]].append(j)
UT={'Chandigarh':'ch','Andaman & Nicobar Islands':'an','Lakshadweep':'ld','Daman & Diu':'dn','Dadra & Nagar Haveli, Gujarat':'dn','Dadra & Nagar Haveli':'dn','Jammu & Kashmir':'la','Gujarat':'gj','Maharashtra':'mh'}
EX=[(r'\bSectt\.?','Secretariat'),(r'\bInd\.? (?=Area|Est)','Industrial '),(r'\bI\.?E\.?$','Industrial Estate'),(r'\bRly\.?\b','Railway'),(r'\b(R\.?S\.?|Rs)$','Railway Station'),(r'\bStn\b','Station'),(r'\bUniv\b\.?','University'),(r'\bEngg\b','Engineering'),(r'\bGovt\b\.?','Government'),(r'\bColleger\b','College'),(r'Chandgiarh','Chandigarh'),(r'\bJn$','Junction'),(r'\bBk\b','BK'),(r'^Nodal (?:Parcel )?(?:Speed Post )?(?:Delivery )?(?:Speed Post|Speed POST|Centre|Center|Office)?,?\s*','')]
CAPS={'GPO','MIDC','GIDC','CRPF','BSF','NTPC','IBC','II','III','IV','IIT','BHEL','BHU','NIT','AIIMS','DLF','HMT','ITI','BEML','ISRO','ONGC','SAF','IOC','NFL','RCF','HEC','SAIL','BK','TPS','UPSC','AMU','PAC','HAL','BARC','NDA','INS','IAF','ECIL','NAL','IISC','GB','PG','HP','KD','AB'}
def nice(n):
    n=re.sub(r'\s+(?:S\.?\s?O|H\.?\s?O|B\.?\s?O|MDG)\b\.?\s*(?:\S.*)?$','',n).strip()
    for a,b in EX:n=re.sub(a,b,n)
    n=re.sub(r"[A-Za-z][A-Za-z'.]*",lambda m:m[0].upper() if m[0].upper() in CAPS and len(m[0])>1 and m[0].upper() not in('AB',) else m[0].title() if m[0].isupper() and len(m[0])>2 and '.' not in m[0] else m[0],n)
    return re.sub(r'\s+',' ',n).strip(' ,.-') 
Z=pickle.load(open(B+'out12/pin.pkl','rb'));ZR,ZP=Z['R'],Z['P'];by=collections.defaultdict(list);A5={};fl=lambda n:re.sub('[^a-z]','',n.lower())
for i,r in enumerate(ZR):by[r[0]].append(i)
for k in range(4):
    for o,S5,c5,a5,b5 in pickle.load(open(f'{B}out12/pin5_{k}.pkl','rb')).values():A5[o['pincode']]=(a5,b5)
def office(pin,n,c):   # where the head office stands, if its point is believable
    a,b=A5[pin];r=max(.01,(b[2]-b[0]+b[3]-b[1])/4);J=[j for j in by.get(pin,[]) if b[0]<=ZP[j][0]<=b[2] and b[1]<=ZP[j][1]<=b[3]]
    J=[j for j in J if ZR[j][2]=='HO'] or [j for j in J if fl(ZR[j][1]).startswith(fl(n)[:9])] or [j for j in J if ZR[j][2]=='PO' and ZR[j][3]]
    J=[j for j in J if np.hypot((ZP[j][0]-c[0])*.92,ZP[j][1]-c[1])<1.3*r]
    return (float(ZP[J[0]][0]),float(ZP[J[0]][1])) if J else None
DLN={'central':'central','east':'east','new delhi':'new-delhi','north':'north','north east':'north-east','north west':'north-west','shahdara':'shahdara','south':'south','south east':'south-east','south west':'south-west','west':'west'}
HX={'194101':(77.577,34.164),'400001':(72.838,18.940)};SX={p['i']:j for j,p in enumerate(pr)}
src=open('../tools/seats/pin7.py').read();ns={'re':re};exec(src[src.index('def cl(n):'):src.index('ti=lambda')],ns);cl=ns['cl'];sn={p['i']:p['n'] for p in pr};good=lambda n:bool(re.search(r"[A-Za-z]{4}",n))
def also(pin,m,s,st):   # the other post offices of a code, by the names people know
    L=[ZR[j] for j in by.get(pin,[])];few=sum(1 for q in L)<=4;o=[];seen={fl(m)}
    for q in sorted(L,key=lambda q:(q[2]=='BO',not q[3])):
        if q[2]=='BO' and not few:continue
        n=nice(cl(q[1]));n=re.sub(r'\s*\(.*','',n)
        if not good(n) or fl(n) in seen or len(n)>34:continue
        seen.add(fl(n));o.append(n)
    T={fl(sn.get(f'{st}-{a[1]}','')) for a in s}
    if o and 'GPO' not in m and (not good(m) or fl(m) not in T):
        k=next((k for k,n in enumerate(o) if fl(n) in T),None)
        if k is None and not good(m):k=0
        if k is not None:m,o[k]=o[k],m;o=[n for n in o if good(n)];cn['better known name']+=1
    return m,o[:7]
R=[];no=[];cn=collections.Counter();AL={}
for pin,n,dn,(x,y),s,state in P:
    s=[] if pin[:3]=='194' or state in('Chandigarh','Andaman & Nicobar Islands','Lakshadweep','Daman & Diu','Dadra & Nagar Haveli, Gujarat','Dadra & Nagar Haveli') else s;st=s[0][0] if s else 'la' if pin[:3]=='194' else UT.get(state,'?');h=office(pin,n,(x,y));cn['at the office' if h else 'middle']+=1;x,y=HX.get(pin) or h or (x,y)
    if s:
        g=G[SX[f'{st}-{s[0][1]}']];f0=min(shapely.distance(G[SX[f'{st}-{a[1]}']],shapely.Point(x,y)) for a in s)*111
        if f0>.8:
            v=shapely.shortest_line(g,shapely.Point(x,y)).coords[0];c0=g.representative_point();w=.12 if f0<4 else 1;x,y=v[0]+(c0.x-v[0])*w,v[1]+(c0.y-v[1])*w;cn['moved into its seat']+=1
    q=shapely.Point(x,y);m=nice(n) or dn
    if not s and st in('gj','mh'):
        j=min(sb[st],key=lambda j:shapely.distance(G[j],q));k=shapely.distance(G[j],q)*111
        if k<25:s=[[st,int(pr[j]['i'].split('-')[1]),10]];cn['nearest seat']+=1
    L=bs[st]
    if not L:no.append((pin,n,state));continue
    z=[i for i in L if DG[i].contains(q)];d=z[0] if z else min(L,key=lambda i:shapely.distance(DG[i],q));km=0 if z else shapely.distance(DG[d],q)*111
    if st=='dl' and dn.lower() in DLN:d=ds.index('dl-'+DLN[dn.lower()]);km=0
    if km>40 and st!='ld':no.append((pin,n,state,round(km)));continue
    if km>3:cn['district over 3 km away']+=1
    m,AL[int(pin)]=also(pin,m,s,st)
    R.append((int(pin),m,d,round(x*1000)-68000,round(y*1000)-6000,[v for a in s for v in a[1:]]))
R.sort();use=sorted({r[2] for r in R});ix={d:i for i,d in enumerate(use)};dl=lambda L:[b-a for a,b in zip([0]+L[:-1],L)]
o=dict(d=[ds[d] for d in use],p=dl([r[0] for r in R]),n='|'.join(r[1] for r in R),o='|'.join(';'.join(AL[r[0]]) for r in R),k=[ix[r[2]] for r in R],x=dl([r[3] for r in R]),y=dl([r[4] for r in R]),c=[len(r[5])//2 for r in R],a=[v for r in R for v in r[5]])
assert not any('|' in r[1] or '|' in ''.join(AL[r[0]]) or ';' in ''.join(AL[r[0]]) for r in R);pk.save(S+'pins.json',o);print(len(R),'PINs',os.path.getsize(S+'pins.json'),'left out',no[:12],cn)
b=pk.load(S+'pins.json');print({k:len(v) for k,v in b.items()});C=np.cumsum(b['c'])
for want in(411038,400053,560034,411045,201301,700091,110019,110001,110017,160017,160016,194101,682001,226001,380001,781001,249201,396230,362520,743101,679101,751001,500081,794001,403401):
    i=next((i for i,r in enumerate(R) if r[0]==want),None);r=i is not None and R[i];print(want,r and (r[1],AL[r[0]],ds[r[2]],[(next((p['n'] for p in pr if p['i']==f"{ds[r[2]][:2]}-{r[5][j]}"),'?'),r[5][j+1]) for j in range(0,len(r[5]),2)]))
print([r[1] for r in R[::700]])
