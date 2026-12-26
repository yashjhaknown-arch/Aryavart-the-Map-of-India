# everything into one small file: rivers by district, dams, tunnels
import pickle,numpy as np,shapely,json,sys,re,collections as C,difflib
B='./';sys.path.insert(0,B+'rv')
from geo import layer
import runpy
import dams as DM
W=pickle.load(open(B+'rv/W.pkl','rb'))
PP,G=layer('./site/data/local.json','d');ID=[p['i'] for p in PP];TR=shapely.STRtree(G);G=np.array(G,object)
DK=list(json.load(open('./site/data/dev.json'))['d']);DX={k:i for i,k in enumerate(DK)}
def pack(v):
    o=[]
    for n in v:
        n=n*2 if n>=0 else -n*2-1
        while n>=32:o.append(chr((n&31|32)+63));n>>=5
        o.append(chr(n+63))
    return ''.join(o)
def line(p,q=1000):
    z=np.rint(np.asarray(p)*q).astype(int);k=np.r_[True,np.any(np.diff(z,axis=0)!=0,axis=1)];z=z[k]
    if len(z)<2:z=np.vstack([z,z[-1:]+[1,0]])
    d=np.diff(np.vstack([[0,0],z]),axis=0);return pack(d.ravel().tolist())
def dist(P):
    pts=shapely.points(P);a,b=TR.query(pts,predicate='intersects');r=np.full(len(P),-1);r[a]=b;m=np.where(r<0)[0]
    if len(m):
        i,j=TR.query_nearest(pts[m],max_distance=.06,all_matches=False);r[m[i]]=j
    return r
def km(p):
    if len(p)<2:return 0
    d=np.radians(np.diff(p,axis=0));m=np.radians((p[1:,1]+p[:-1,1])/2);return float((6371*np.hypot(d[:,0]*np.cos(m),d[:,1])).sum())
# only the longest of a name keeps the first rank, except where they are different great rivers
best=C.defaultdict(float)
for o in W:
    if o['t']==1:best[o['nm']]=max(best[o['nm']],o['km'])
for o in W:
    if o['t']==1 and o['km']<best[o['nm']]*.6 and o['nm'] not in('Bhagirathi','Ganga','Purna'):o['t']=2
    if o['nm']=='Bhagirathi' and o['d'][0].startswith('d-uk'):o['t']=1
OFF={'Ganga':2525,'Brahmaputra':916,'Indus':1114,'Godavari':1465,'Krishna':1400,'Narmada':1312,'Mahanadi':851,'Cauvery':800,'Tapi':724,'Mahi':583,'Brahmani':799,'Pennar':597,'Sabarmati':371,'Subarnarekha':395,'Yamuna':1376,'Gomati':960,'Betwa':590,'Ramganga':596,'Damodar':592}
ADDST={'Ganga':('br','jh'),'Yamuna':('uk','hp')}
W.sort(key=lambda o:(o['t'],-o['km']));R=[];S3=[];n0=0;tot=C.Counter();BA=[]
kx=np.cos(np.radians(23));Ls=[]
def pieces(p,tol):
    g=np.asarray(shapely.simplify(shapely.LineString(p),tol).coords)
    # points close enough together to give each stretch its district
    D=dist(g);o=[];i=0
    while i<len(g)-1:
        d=D[i] if D[i]>=0 else D[i+1];j=i+1
        while j<len(g)-1 and (D[j]==d or D[j]<0 and d<0):j+=1
        o.append((d,g[i:j+1]));i=j
    return o
idx={}
for o in W:
    P=pieces(o['p'],{1:.004,2:.005,3:.006}[o['t']]);P=[(d,q) for d,q in P if d>=0]
    if not P:continue
    row=[]
    for d,q in P:row+=[DX[ID[d]],line(q)]
    if o['t']==3:S3.append([o['nm']]+row);continue
    st=[];L=C.Counter()
    for d,q in P:s=ID[d].split('-')[1];L[s]+=km(q)
    for d,q in P:
        s=ID[d].split('-')[1]
        if s not in st and L[s]>=12:st.append(s)
    if o['t']==1 and o['km']==best[o['nm']] and o['nm'] in ADDST and ADDST[o['nm']][1] not in st:a,b=ADDST[o['nm']];st.insert(st.index(a)+1,b)
    ba=re.sub(r'\s+',' ',o['ba'] or '');BA.append(ba) if ba not in BA else 0
    e=o['end'][1];to=''
    if e['big'] is not None:to='>'
    elif e['sea']:to='~'
    elif e['out']:to='|'
    off=OFF.get(o['nm']) if o['t']==1 and o['km']==best[o['nm']] else None
    o['ix']=len(R);o['big']=e['big'];R.append([o['nm'],o['t'],BA.index(ba),off or int(round(o['km'],-1)) or 10,1 if off else 0,to,'.'.join(st),*row]);Ls.append((shapely.LineString(np.asarray(o['p'])*[kx,1]),o))
print('rivers',len(R),'small',len(S3),'bytes',len(json.dumps(R,ensure_ascii=False)),len(json.dumps(S3,ensure_ascii=False)),BA)
# what it runs into
O2=pickle.load(open(B+'rv/stems2.pkl','rb'));NMAP={}
for o in W:NMAP[o['id']]=o['nm']
for L,o in Ls:
    r=R[o['ix']]
    if r[5]=='>':t=O2[o['big']];r[5]='>'+NMAP.get(t['id'],'')
    if r[5]=='>' or r[5]=='>'+r[0]:r[5]=''
TOF={('Wainganga',1):'>Pranhita',('Wardha',1):'>Pranhita',('Baitarani',1):'~',('Ganga',1):'~',('Indus',1):'|',('Mahi',1):'~',('Luni',1):'=the Rann of Kutch',('Barak',1):'|',('Kosi',1):'>Ganga',('Gandak',1):'>Ganga',('Subansiri',1):'>Brahmaputra',('Lohit',1):'>Brahmaputra',('Dhansiri',1):'>Brahmaputra',('Kopili',1):'>Brahmaputra',('Jhelum',1):'|',('Bhagirathi',1):None}
seen={}
for r in list(R):
    k=(r[0],r[1])
    if TOF.get(k) and not(k[0]=='Bhagirathi'):r[5]=TOF[k]
    # the lower Ganga and the upper Barak are drawn as one river with the rest of it
    if k in(('Ganga',1),('Barak',1)):
        if k in seen:seen[k]+=r[7:];r[1]=9
        else:seen[k]=r
ix={}
for i,r in enumerate(R):ix.setdefault((r[0],r[1]),i)
BIG={o['id']:o.get('ix') for o in W}
for L,o in Ls:
    r=R[o['ix']]
    if isinstance(r[5],str) and r[5][:1]=='>':
        k=BIG.get(O2[o['big']]['id']) if o.get('big') is not None and (r[0],r[1]) not in TOF else None
        if k is None:k=ix.get((r[5][1:],1),ix.get((r[5][1:],2)))
        if k is not None:r[5]=k
# dams
D=DM.load();T3=shapely.STRtree([L for L,_ in Ls])
RN=runpy.run_path;norm=lambda s:re.sub(r'[^a-z]','',re.sub(r'\b(nadi|river|nala|nalla|nallah|r|n)\b','',s.lower())).replace('sutlej','satluj').replace('aa','a').replace('sone','son')
hitn=0
for o in D:
    if not o['x']:raise SystemExit(o)
    pt=shapely.Point(o['x']*kx,o['y']);c=T3.query(pt.buffer(.09));best2=None
    nr=norm(o['r'])
    for j in c:
        L,w=Ls[j];d=L.distance(pt);s=difflib.SequenceMatcher(None,nr,norm(w['nm'])).ratio() if nr else 0
        if nr and s>=.8 and d<.09 or d<.006 and (o['h']>=25 or not nr and d<.004):
            k=(s>=.8,-d)
            if best2 is None or k>best2[0]:best2=(k,w,L)
    if best2:
        o['ri']=best2[1]['ix'];hitn+=1
        if o.get('snap'):
            q=best2[2].interpolate(best2[2].project(pt));o['x'],o['y']=q.x/kx,q.y
    else:o['ri']=-1
dd=dist(np.array([[o['x'],o['y']] for o in D]));bad=[]
for o,i in zip(D,dd):
    if i<0:
        j=TR.nearest(shapely.Point(o['x'],o['y']));i=j
    o['d']=DX[ID[i]];s=ID[i].split('-')[1]
    if s!=o['s'].lower() and o['h']>=30:bad.append((o['n'],o['s'],ID[i]))
print('dams',len(D),'on a drawn river',hitn,'state differs',len(bad),bad[:30])
D.sort(key=lambda o:(o['d'],round(o['x'],1),o['y']))
RL=[];RI={}
def ri(o):
    if o['ri']>=0:return o['ri']
    r=o['r']
    if not r:return -1
    r=re.sub(r'\s*/\s*',' / ',r)
    if r not in RI:RI[r]=len(RL);RL.append(r)
    return -2-RI[r]
rx=[ri(o) for o in D]
pos=[];px=py=0
for o in D:
    X=int(round(o['x']*1000));Y=int(round(o['y']*1000));pos+=[X-px,Y-py];px,py=X,Y
dl=[];pd=0
for o in D:dl.append(o['d']-pd);pd=o['d']
now=[[i,o['mw'],o['t'],o['q']] for i,o in enumerate(D) if o['mw'] or o['t'] or o['q']!='wris']
M=dict(n='\n'.join(o['n'] for o in D),x=pack(pos),d=pack(dl),h=pack([int(round(o['h']*10)) for o in D]),y=pack([o['a'] for o in D]),s=''.join(str(o['st']) for o in D),r=pack([v+1 for v in rx]),rn='\n'.join(RL),u=now)
print('dam bytes',{k:len(json.dumps(v,ensure_ascii=False)) for k,v in M.items()})
# tunnels
tm=runpy.run_path('../tools/rivers/tun.py');TT=[];SK={**DM.S,**tm['S']};keys=[]
def src(k):
    if k not in keys:keys.append(k)
    return keys.index(k)
for u in M['u']:u[3]=src(u[3])
src('wris');td=dist(np.array([[t[2],t[3]] for t in tm['T']]))
for t,i in zip(tm['T'],td):
    if i<0:i=TR.nearest(shapely.Point(t[2],t[3]))
    TT.append([t[0],t[1],round(t[2],4),round(t[3],4),DX[ID[i]],t[4],t[5],t[6] or 0,-1 if t[7] is None else t[7],t[8],src(t[9])])
print('tunnel places',[(t[0][:22],DK[t[4]][2:]) for t in TT])
src('pibd');src('cea');src('pib');src('rail')
import pyarrow.parquet as pq
BC=C.Counter(r['bacode'] for r in pq.read_table(B+'rv/wris/WRIS_Dams.parquet',columns=['bacode','dm_status']).to_pylist() if r['dm_status']!='Proposed')
BN={n:BC[k] for n,k in dict(Indus='01',Ganga='2A',Brahmaputra='2B',Godavari='03',Krishna='04',Cauvery='05',Subarnarekha='06',Brahmani='07',Mahanadi='08',Pennar='09',Mahi='10',Sabarmati='11',Narmada='12',Tapi='13').items()}
print(BN)
out=dict(b=BA,r=R,w=S3,m=M,t=TT,s=[SK[k] for k in keys],k=keys.index('wris'),kk={k:keys.index(k) for k in('wris','cea','pibd','pib','rail')},d=DK,bn=BN)
j=json.dumps(out,ensure_ascii=False,separators=(',',':'));open(B+'rv/rivers.json','w').write(j);print('file',len(j.encode()))
pickle.dump((D,W),open(B+'rv/out.pkl','wb'))
