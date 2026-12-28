# every SAGE segment → today's assembly seat; the Lok Sabha seat is known from its candidates and is checked against the official result
import json,pickle,re,collections,difflib,os,sys,numpy as np,math
sys.path.insert(0,'tools/booths');from sc import SC
B='work/';J=json.load(open(B+'site.json'));AP=json.load(open(B+'acpoly.json'))
R=math.pi/180;sc=1000/((97.6-68)*R);my=lambda y:math.log(math.tan(math.pi/4+y*R/2));y0=my(37.3);proj=lambda x,y:((x-68)*R*sc,(y0-my(y))*sc)
from shapely.geometry import Polygon,Point
from shapely import prepare
PG={}
for i,n,c,d,rings in AP:
    q=Polygon()
    for r in sorted((Polygon(r).buffer(0) for r in rings if len(r)>3),key=lambda r:-r.area):q=q.symmetric_difference(r)
    PG[i]=q
[prepare(q) for q in PG.values()];CE={i:(q.centroid.x,q.centroid.y,math.sqrt(q.area)) for i,q in PG.items()};pickle.dump(PG,open(B+f'pg{sys.argv[1][:2]}.pkl','wb'))
SY=[('gramin','rural'),('dakshin','south'),('uttar','north'),('purba','east'),('purva','east'),('purv','east'),('paschim','west'),('paschima','west'),('pashchim','west'),('cantt','cantonment'),('burdwan','bardhaman'),('central','madhya')]
import functools
@functools.lru_cache(None)
def norm(s,syn=1):
    s=re.sub(r'^\d+\s*-\s*','',s.lower());s=re.sub(r'\(.*?\)?$|\([^)]*\)','',s);s=re.sub(r'\b(sc|st|gen|bl)\b\s*$','',s.strip())
    w=re.sub(r'[^a-z ]',' ',s).split()
    if syn:w=[dict(SY).get(x,x) for x in w]
    s=''.join(w)
    for a,b in(('aa','a'),('ee','i'),('oo','u'),('w','v'),('sh','s'),('th','t'),('dh','d'),('bh','b'),('kh','k'),('gh','g'),('ph','p'),('ch','c'),('z','j'),('y','i')):s=s.replace(a,b)
    return re.sub(r'(.)\1',r'\1',s)
@functools.lru_cache(None)
def cn(s):return re.sub(r'[^a-z]','',re.sub(r'\b(dr|shri|smt|adv|prof|sri|km|kumari|alias|urf)\b','',s.lower()))
@functools.lru_cache(None)
def sim(a,b):
    a,b=cn(a),cn(b);return 1 if a==b else difflib.SequenceMatcher(None,a,b).ratio()
AC=collections.defaultdict(list)
for i,n,c,d,_ in AP:AC[i.split('-')[0]].append((i,n,c,d))
LS=collections.defaultdict(dict)
for k,v in J['ls'].items():
    for e in v:
        if e[1]==0:LS[(k.split('-')[0],e[0])][k]=e
LSN=dict(J['lsn']);OUT={};rep=[]
for Y in(2024,2019):
    for st in sys.argv[1].split(','):
        f=B+f'raw/{st}{Y}.pkl'
        if not os.path.exists(f):continue
        S=pickle.load(open(f,'rb'));pcs=dict(LS[(st,Y)]);seg=[]
        if st=='jk' and Y==2019:pcs.update(LS.get(('la',Y),{}))
        if st=='dn':pass
        for x in S:
            tot=x['v'].sum(0);o=np.argsort(-tot)[:4];top=[(x['c'][j][0],int(tot[j])) for j in o if x['c'][j][0]]
            best=[]
            for k,e in pcs.items():
                s=sum(max((sim(a[0],t[0]) for t in top),default=0)>.72 for a in e[4][:3]);best.append((s,k))
            best.sort(reverse=True);pc=best[0][1] if best and best[0][0]>=1 and (len(best)<2 or best[0][0]>best[1][0]) else None
            P=[proj(b[4],b[3]) for b in x['b'] if b[3]==b[3]];med=tuple(np.median(np.array(P),0)) if P else None
            seg.append((x['n'],pc,med,[b[0] for b in best[:2]]))
        C=AC[st]+(AC['la'] if st=='jk' else []);cand=[]
        for q,(n,pc,med,_) in enumerate(seg):
            for i,an,c,d in C:
                same=pc is None or f'{i.split("-")[0]}-ls-{c}'==pc;b=norm(n.split(',')[0].split('|')[0]);a=norm(an)
                if not same and (med is None or math.hypot(CE[i][0]-med[0],CE[i][1]-med[1])>CE[i][2]*3+3) and a!=b:continue
                r=1 if a==b else difflib.SequenceMatcher(None,a,b).ratio()
                near=False if med is None else PG[i].distance(Point(med))
                g=r+(.45 if same else 0)+(0 if med is None else .25 if near<.5 else .1 if near<4 else -.3 if near>25 else 0)
                if r>.45:cand.append((g,r,q,i,same,near))
        cand.sort(key=lambda x:-x[0]);uq=set();ui=set();M={}
        old=(st in('as','jk') and Y==2019)
        for g,r,q,i,same,near in cand:
            if q in uq or i in ui or g<.95 or old:continue
            uq.add(q);ui.add(i);M[q]=(i,round(r,2),same,None if near is False else round(near,1))
        for q,(n,pc,med,bs) in enumerate(seg):OUT[f'{Y}|{st}|{n}']=dict(ac=M.get(q,(None,))[0],pc=pc)
        no=[(seg[q][0],seg[q][1],seg[q][3]) for q in range(len(seg)) if q not in M and not old];odd=[(seg[q][0],m) for q,m in M.items() if m[1]<.8 or not m[2] or (m[3] or 0)>4];nop=[s[0] for s in seg if s[1] is None]
        miss=[n for i,n,c,d in C if i not in ui]
        if no or odd or nop or miss and not old:print(Y,st,len(seg),'joined',len(M),'| not joined',no[:12],'| odd',odd[:14],'| no LS seat',nop[:8],len(nop),'| seats without',miss[:14] if not old else '')
json.dump(OUT,open(B+'map2_'+sys.argv[1][:2]+'.json','w'),ensure_ascii=False)
