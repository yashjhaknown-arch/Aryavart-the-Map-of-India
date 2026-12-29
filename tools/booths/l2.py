# where each booth stands. exact points stay if they lie in their seat; named booths are looked up in the 2017 list; the rest take the place of the booth at the same position in the list
import pickle,json,glob,os,sys,re,math,collections,numpy as np
from rapidfuzz import fuzz,process
sys.path.insert(0,'work/booth')
B='work/booth/';M={}
for f in glob.glob(B+'map2_*.json'):M.update(json.load(open(f)))
from shapely import contains_xy,distance,points,prepare
PG=pickle.load(open(B+'pgup.pkl','rb'));AP=json.load(open(B+'acpoly.json'));NM={i:n for i,n,*_ in AP}
R=math.pi/180;sc=1000/((97.6-68)*R);y0=math.log(math.tan(math.pi/4+37.3*R/2))
def proj(x,y):return (x-68)*R*sc,(y0-np.log(np.tan(np.pi/4+y*R/2)))*sc
def nm(s):
    s=re.sub(r'\b(govt|government|primary|upper|school|p\.?s|u\.?p\.?s|room|no|kaksh|kamra|vidyalay|vidyalaya|prathmik|prathamik|building|bhawan|bhavan|east|west|north|south|side|wing|part|left|right|middle|high|sec|sr|jr|junior|senior|the|of|and|at|new|old|z|zp|g|r|k|centre|center|anganwadi|aanganwadi|panchayat|office|hall|community)\b',' ',re.sub(r'[^a-z0-9 ]',' ',s.lower()));s=re.sub(r'\d+',' ',s)
    for a,b in(('aa','a'),('ee','i'),('oo','u'),('w','v'),('sh','s'),('th','t'),('dh','d'),('bh','b'),('kh','k'),('gh','g'),('ph','p'),('ch','c'),('z','j'),('y','i')):s=s.replace(a,b)
    return ' '.join(re.sub(r'(.)\1',r'\1',s).split())
from tr import name as _tr
def en(s):
    return _tr(s)[0] or '' if s and re.search('[\u0900-\u0dff]',s) else s
P0=pickle.load(open(B+'../out12/ps.pkl','rb'));XY=pickle.load(open(B+'../out12/ps8.pkl','rb'))[2];LI=collections.defaultdict(list)
SN={}
for i,(st,ac,part,lo,la,an,bn) in enumerate(P0):
    x,y=XY[i]
    if x==x and y==y and 60<x<100:LI[(st,ac)].append((part,x,y,bn))
    SN[(st,ac)]=an.strip()
# elections held soon before or after another one, in the same stations: the booth of the same number stands where it stood then
REF={('dl','2014'):'list',('dl','2015v'):'list',('mn','2022v'):'2024',('ap','2014'):'list3',('uk','2014'):'list3',('kl','2016v'):'list3',('wb','2016v'):'list',('wb','2014'):'list',('mz','2009'):'2014',('br','2020v'):'2019',('rj','2018v'):'2019',('rj','2023v'):'2024',('wb','2021v'):'2024',('tn','2021v'):'2019',('hr','2014v'):'2014',('dn','2009'):'2019',('mz','2018v'):'2019',('mz','2013v'):'2014',('uk','2017v'):'list3',('pb','2017v'):'list3',('up','2017v'):'list3',('mh','2014v'):'list3',('br','2015v'):'list3',('br','2025v'):'2024',('tn','2016v'):'list3',('tn','2011v'):'2009',('hr','2009v'):'2009',('mn','2014'):'2019',('hr','2019v'):'2019',('hr','2024v'):'2024',('hr','2014'):'list3',('py','2016v'):'list3',('py','2014'):'list3',('py','2021v'):'2019',('py','2026v'):'2024',('py','2011v'):'2009',('dn','2014'):'2019',('mh','2024v'):'2024',('ap','2019v'):'2019',('ap','2024v'):'2024'}
# the middle of each inhabited island of Lakshadweep, from the outlines of the villages
ISL=dict(agatti=(72.191,10.851),kadmat=(72.775,11.219),amini=(72.725,11.124),kavaratti=(72.633,10.559),andr=(73.681,10.812),kiltan=(73.005,11.482),chetlat=(72.711,11.692),bitra=(72.187,11.598),kalpeni=(73.643,10.074),minicoy=(73.046,8.291))
def base(s):
    m=re.match(r'\s*(\d+)',str(s or ''));return int(m[1]) if m else None
EX={'Government (ECI polling station GPS)','Government (KGIS polling station)','Government (Odisha CEO booth map)','Government (UDISE+ school)','Government (UDISE+ village schools)','Government (KGIS polling area)'}
def near(q,x,y,tol=1.2):
    X,Yy=proj(x,y);return distance(q,points(X,Yy))<=tol
def crowd(xy):# a point that carries a third of a seat is a stand-in, not a place
    k=[(round(float(a),4),round(float(b),4)) for a,b in xy];c=collections.Counter(z for z in k if z[0]==z[0]);n=max(1,sum(c.values()));bad={z for z,v in c.items() if v>60 and v>.3*n or v>25 and v>.6*n};return np.array([z in bad for z in k],bool)
for _k,_l in list(LI.items()):
    if len(_l)>25:
        _w=crowd([(l[1],l[2]) for l in _l])
        if _w.any():
            LI[_k]=[l for l,w in zip(_l,_w) if not w]
            if len(LI[_k])<10:del LI[_k]
from seqpl import place
OTHER={}
def exact(st,y):# the booths of the other election that stand at a known place: {seat:{number:(x,y)}}
    if (st,y) not in OTHER:
        D={};g=B+f'raw/{st}{y}l.pkl'
        if os.path.exists(g):
            for x in pickle.load(open(g,'rb')):
                if x['ac'] and x['ac'].startswith(st):_w=crowd(zip(x['x'],x['y']));D[x['ac']]={base(b[0]):(float(u),float(v)) for b,u,v,k,w in zip(x['b'],x['x'],x['y'],x['s'],_w) if k in(1,2,4) and base(b[0]) and not w}
        OTHER[(st,y)]=D
    return OTHER[(st,y)]
def seq(st,KEY,ac,b,lon,lat,src,L):# booths of which only the number is known: from the same seat's list in the other election and in 2017, laid side by side
    if KEY not in('2019','2024') or not ac or st in('as','jk','la'):return
    li=[exact(st,'2024' if KEY=='2019' else '2019').get(ac,{}),{base(l[0]):(l[1],l[2]) for l in L if base(l[0]) and base(l[0])<2000}]
    no=np.array([base(z[0]) or 0 for z in b]);cap=max(1.35*len(b)+30,1.1*max([max(l) for l in li if l] or [0]))
    g=no[no>0];top=max([max(l) for l in li if l] or [0])
    if top and len(g) and np.quantile(g,.02)>1.05*top and np.quantile(g,.98)-np.quantile(g,.02)<cap:no=np.where(no>0,no-int(np.quantile(g,.0))+1,0);T['numbers that run on from seat to seat']+=1
    li[0]={k:v for k,v in li[0].items() if k<=cap}
    for j in np.where((no>cap)|(no<1))[0]:no[j]=no[j-1] if j and no[j-1]<=cap else 0# a misread number: next to the row above
    kn=np.isin(src,(1,2,4))&(no>0);w=np.isin(src,(0,3))&(no>0)
    if not w.any():return
    if max(map(len,li))<15:return
    i=np.where(no>0)[0];X,Q=place(no[i],np.c_[lon,lat][i].astype(float),kn[i],li,int(no.max()));p=i[(Q>0)&w[i]];q=(Q>0)&w[i];lon[p]=X[q,0];lat[p]=X[q,1];src[p]=5;T['from the other election']+=int((Q[w[i]]==1).sum());T['from the list']+=int((Q[w[i]]==2).sum())
    g=np.where((src>0)&(src!=3)&(no>0))[0]
    for j in np.where(np.isin(src,(0,3))&(no>0))[0]:
        if len(g):
            h=g[np.argmin(np.abs(no[g]-no[j]))]
            if abs(no[h]-no[j])<=3:lon[j],lat[j]=lon[h],lat[h];src[j]=5;T['next to its neighbour']+=1
T=collections.Counter()
for st in sys.argv[2].split(','):
    KEY=sys.argv[1];Y=int(KEY[:4]);f=B+f'raw/{st}{KEY}.pkl'
    if not os.path.exists(f):continue
    S=pickle.load(open(f,'rb'));old=st=='as' and Y<2024 or st=='jk' and Y<2022
    ref=REF.get((st,KEY))
    if ref in('list','list3'):pass# the list of 2017 has the numbers of this very election, so sheets of which only the first pages exist are placed right as well
    elif ref and os.path.exists(B+f'raw/{st}{ref}l.pkl'):
        for x in pickle.load(open(B+f'raw/{st}{ref}l.pkl','rb')):
            if x['ac'] or x['pc']=='dn-ls-1':LI[(st,int(x['ac'].split('-')[1]) if x['ac'] else 1)]=[(base(b[0]),float(u),float(v),b[1] or b[2]) for b,u,v,k in zip(x['b'],x['x'],x['y'],x['s']) if k>0 and u==u and base(b[0])]
    else:ref=None
    if not old:# a list whose stations do not lie in the seat of that number belongs to another seat
        for (s1,a1),l in list(LI.items()):
            q1=PG.get(f'{st}-{a1}') if s1==st else None
            if q1 is not None and len(l)>=30 and near(q1,np.array([t[1] for t in l],float),np.array([t[2] for t in l],float)).mean()<.5:del LI[(s1,a1)];T['lists of another seat']+=1
    for y in('2019','2024','2014'):# a seat that neither the list nor that election has: another election
        g=B+f'raw/{st}{y}l.pkl'
        if old or not os.path.exists(g) or y==KEY:continue
        for x in pickle.load(open(g,'rb')):
            if x['ac'] and x['ac'].split('-')[0]==st and not LI.get((st,int(x['ac'].split('-')[1]))):
                l=[(base(b[0]),float(u),float(v),b[1] or b[2]) for b,u,v,k in zip(x['b'],x['x'],x['y'],x['s']) if k>0 and u==u and base(b[0])]
                if l:l=[q for q,w in zip(l,crowd([(q[1],q[2]) for q in l])) if not w]
                if len(l)>10:LI[(st,int(x['ac'].split('-')[1]))]=l
    ol={(s,a):nm(n) for (s,a),n in SN.items() if s==st or st=='jk' and s in('jk','la')} if old else {}
    for x in S:
        m=M[f"{KEY}|{st}|{x['n']}"];ac=m['ac'];b=x['b'];n=len(b);q=PG.get(ac)
        b2=b;b=[(z[0],en(z[1]),z[2]) for z in b] if any(z[1] and re.search('[\u0900-\u0dff]',z[1]) for z in b[:40]) else b
        lon=np.array([z[4] for z in b2],float);lat=np.array([z[3] for z in b2],float);ty=[z[5] for z in b2]
        kind=np.array([0 if t is None else 3 if t.startswith('Inferred') else 1 if t.replace(' (same building)','') in EX else 2 for t in ty])# 1 exact 2 by village or address 3 estimated 0 none
        kind[~(lon==lon)]=0
        if n and (kind>0).any():
            _w=crowd(np.where((kind>0)[:,None],np.c_[lon,lat],np.nan));T['stand-in points']+=int(_w.sum());kind[_w]=0
        if st=='ld':# the name of every station ends with its island
            for j in range(n):
                k=next((v for q,v in ISL.items() if q in (b[j][1] or '').lower()),None)
                if k:lon[j],lat[j]=k;kind[j]=2
        if q is not None and n:
            i=np.where(kind>0)[0]
            if len(i):
                ok=near(q,lon[i],lat[i]);T['outside its seat']+=int((~ok & (kind[i]!=3)).sum());kind[i[~ok]]=0
        if ac:L=LI.get((st,int(ac.split('-')[1])),[]) if st!='la' else []
        elif old:
            k=process.extractOne(nm(x['n']),ol,score_cutoff=80);L=LI.get(k[2],[]) if k else []
        else:L=LI.get((st,1),[]) if st in('ch','ld','dn') else []
        L=sorted(L,key=lambda t:(t[0] if isinstance(t[0],(int,np.integer)) else base(t[0]) or 10**6,t[1],t[2],str(t[3])))# in the order of the numbers, not of their letters;T['booths']+=n
        if L and q is None and old:# old seats: only places of the list that lie in the state and not far from the rest of the seat
            la=np.array([(l[1],l[2]) for l in L],float);ok=np.zeros(len(L),bool)
            for k2,q2 in PG.items():
                if k2[:2]==st or st=='jk' and k2[:2]=='la':ok|=near(q2,la[:,0],la[:,1])
            c=np.median(la,0);d=np.hypot((la[:,0]-c[0])*np.cos(np.radians(c[1])),la[:,1]-c[1])*111.2;ok&=d<max(25,3*np.median(d));T['list places left out']+=int((~ok).sum());L=[l for l,o in zip(L,ok) if o]
        if q is None and n and old:# old seats have no outline here: the place must lie in the state and within 15 km of the booths of the seat's list
            i=np.where(kind>0)[0]
            if len(i):
                ok=np.zeros(len(i),bool)
                for k2,q2 in PG.items():
                    if k2[:2]==st or st=='jk' and k2[:2]=='la':ok|=near(q2,lon[i],lat[i])
                if L:
                    c=np.array([(l[1],l[2]) for l in L],float);d=np.sqrt((((lon[i][:,None]-c[None,:,0])*np.cos(np.radians(lat[i]))[:,None])**2+(lat[i][:,None]-c[None,:,1])**2).min(1))*111.2;ok&=d<15
                T['outside its old seat']+=int((~ok).sum());kind[i[~ok]]=0
        if L and q is not None:
            la=np.array([(l[1],l[2]) for l in L]);ok=near(q,la[:,0],la[:,1]);L=[l for l,o in zip(L,ok) if o]
        src=np.array([1 if k==1 else 2 if k==2 else 3 if k==3 else 0 for k in kind])
        if L:
            ln=[nm(l[3] or '') for l in L];nL=len(L);want=[j for j in range(n) if src[j] in(0,3) and (b[j][1] or b[j][2])]
            used=np.full(n,-1)
            if want:
                qn=[nm((b[j][1] or '')+(' ' if b[j][1] and b[j][2] and b[j][2] not in b[j][1] else '')+(b[j][2] if b[j][2] and (not b[j][1] or b[j][2] not in b[j][1]) else '')) for j in want]
                D=process.cdist(qn,ln,scorer=fuzz.token_set_ratio,dtype=np.uint8);E=process.cdist(qn,ln,scorer=fuzz.ratio,dtype=np.uint8)
                pos=np.arange(nL)/max(1,nL-1)
                for a,j in enumerate(want):
                    if len(qn[a])<4:continue
                    off=np.abs(pos-j/max(1,n-1));s=np.maximum(E[a],D[a]*.96)-120*np.maximum(0,off-.04);k=int(np.argmax(s))
                    if max(E[a][k],D[a][k]*.96)>=86 and off[k]<.12 and len(ln[k])>=4:
                        if src[j]==0 or src[j]==3:lon[j],lat[j]=L[k][1],L[k][2];src[j]=4;used[j]=k
            seq(st,KEY,ac,b,lon,lat,src,L)
            if ref:# by the number, when both elections count the stations alike
                no=[base(z[0]) for z in b];mx=max([z for z in no if z] or [0]);ix={}
                for k,l in enumerate(L):ix.setdefault(base(l[0]),k)
                if mx and (ref=='list' or abs(max(ix)/mx-1)<.03):
                    for j in range(n):
                        if src[j]==0 and no[j] in ix:k=ix[no[j]];lon[j],lat[j]=L[k][1],L[k][2];src[j]=5;used[j]=k;T['by number']+=1
            # the rest: between the neighbours that are known in the list
            an=[(j,used[j]) for j in range(n) if used[j]>=0]
            # keep a rising chain of anchors
            ch=[]
            for j,k in an:
                while ch and ch[-1][1]>k:ch.pop()
                ch.append((j,k))
            ax=[-1]+[c[0] for c in ch]+[n];ay=[-1]+[c[1] for c in ch]+[nL]
            for j in np.where(src==0)[0]:
                k=int(round(np.interp(j,ax,ay)));k=min(max(k,0),nL-1);lon[j],lat[j]=L[k][1],L[k][2];src[j]=5
        if not L:seq(st,KEY,ac,b,lon,lat,src,[])
        i=np.where(src==0)[0]
        g=np.where(src>0)[0]
        if len(i) and len(g):
            for j in i:
                a=g[g<j];c=g[g>j];h=a[-1] if len(a) and (not len(c) or j-a[-1]<=c[0]-j) else c[0];lon[j],lat[j]=lon[h],lat[h];src[j]=5
        T.update({f's{k}':int(v) for k,v in zip(*np.unique(src,return_counts=True))});x['x']=lon;x['y']=lat;x['s']=src;x['ac']=ac;x['pc']=m['pc']
    pickle.dump(S,open(B+f'raw/{st}{KEY}l.pkl','wb'),4)
print(sys.argv[1],sys.argv[2][:8],dict(T));json.dump(dict(T),open(B+f'raw/_l{sys.argv[1]}{sys.argv[2][:2]}.json','w'))
