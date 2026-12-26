# the register paired with the older list, by name, state, height and year -> rv/ndm.pkl
import json,re,collections as C,math,sys,pickle,difflib
B='./';sys.path.insert(0,B+'rv')
import pyarrow.parquet as pq,numpy as np,shapely,dams as DM
from geo import layer
PP,G=layer('./site/data/local.json','d');ID=[p['i'] for p in PP];DN=[p['n'] for p in PP]
P=pickle.load(open(B+'rv/nd.pkl','rb'));print('test rows',[(p['dm_name'],p['s'],p['ht_found'],p['cmp_year']) for p in P if re.search(r'(?i)\b(demo|test|dummy|sample|abc|xyz)',p['dm_name'])])
P=[p for p in P if not re.match(r'(?i)demo\d*$',p['dm_name'].strip())]
AL={('mh','osmanabad'):'dharashiv',('mh','aurangabad'):'chhatrapatisambhajinagar',('mh','ahmednagar'):'ahilyanagar',('mh','ahmadnagar'):'ahilyanagar',('gj','kachchh'):'kutch',('mh','bid'):'beed',('cg','korea'):'koriya',('cg','utt arbastarkanker'):'kanker',('tn','uthagamandalam'):'nilgiris',('up','allahabad'):'prayagraj',('od','bauda'):'boudh',('ap','ysr'):'ysr',('ts','bhadradri'):'bhadradrikothagudem',('ts','komarambheem'):'kumurambheemasifabad',('mp','narmadapuram'):'narmadapuram',('mp','hoshangabad'):'narmadapuram'}
nn=lambda s:re.sub(r'[^a-z]','',(s or '').lower());DS=C.defaultdict(list)
for k,d in enumerate(ID):DS[d.split('-')[1]].append((nn(DN[k]),k))
ch={}
def fd(s,n):
    key=(s,n)
    if key not in ch:
        a=nn(n);a=AL.get((s,a),a);m=[(difflib.SequenceMatcher(None,a,b).ratio()+(.2 if a and (b in a or a in b) else 0),k) for b,k in DS[s]];ch[key]=max(m) if m else(0,-1)
    return ch[key]
far=[]
for p in P:
    p['dk']=None;p['doff']=0
    if p['district']:
        r,k=fd(p['s'],p['district'])
        if r>=.75:p['dk']=k;p['doff']=round(G[k].distance(shapely.Point(p['x'],p['y']))*108,1)
        if p['doff']>=30:far.append(p)
print('far from the named district',len(far),C.Counter((p['s'],p['district'],DN[p['dk']]) for p in far).most_common(40))
# old list
W=[r for r in pq.read_table(B+'rv/wris/WRIS_Dams.parquet').to_pylist() if r['dm_status']!='Proposed'];O=[]
for r in W:
    y=re.search(r'\d{4}',str(r['dm_cmp_yr'] or ''));O.append(dict(c=(r['nrld_no'] or '').strip().upper(),n=DM.name(r['dm_name']),raw=r['dm_name'],s=r['state'].lower(),x=r['bbox']['xmin'],y=r['bbox']['ymin'],h=DM.num(r['dm_height']),a=int(y[0]) if y else 0,rv=r['rivcode'],dt=r['dtcode'],st=r['dm_status']))
print(sorted({o['s'] for o in O}))
bc={o['c']:o for o in O if o['c']};m={}
for i,p in enumerate(P):
    o=bc.get(p['PIC'].strip().upper())
    if o is not None and o['s']==p['s']:m[i]=o;o['m']=i
print('by code',len(m))
key=lambda s:re.sub(r'(.)\1',r'\1',re.sub(r'[^a-z]','',re.sub(r'\b(dam|tank|project|reservoir|hep|hpp|mi|m\.i|irrigation|scheme|minor|medium|major|the|no|distt|storage|percolation|barrage|weir|nhpc|sjvnl|ntpc|ujvnl|lower|upper)\b','',re.sub(r'\(.*?\)','',s).lower()))).replace('aa','a').replace('ee','i').replace('oo','u').replace('w','v')
F=[o for o in O if 'm' not in o];N=[i for i in range(len(P)) if i not in m];kx=.92
T=shapely.STRtree([shapely.Point(o['x']*kx,o['y']) for o in F]);cand=[]
for i in N:
    p=P[i];pt=shapely.Point(p['x']*kx,p['y']);a=key(p['dm_name'])
    for j in T.query(pt.buffer(.07)):
        o=F[j];d=math.hypot((o['x']-p['x'])*kx,o['y']-p['y'])*111;b=key(o['n']);r=difflib.SequenceMatcher(None,a,b).ratio();h=abs((p['ht_found'] or 0)-o['h'])<=max(1.2,.12*(o['h'] or 0)) if o['h'] else 0;y=bool(o['a'] and p['cmp_year'] and abs(o['a']-p['cmp_year'])<=1)
        q=r*3+(d<.35)*1.2+(d<1.2)*.7+h*.7+y*.6-d*.12
        if r>=.62 and d<7.5 or d<.35 and (h or y) or d<.12:cand.append((q,i,j,round(r,2),round(d,2),h,y))
cand.sort(reverse=True);ui=set();uj=set();by=C.Counter()
for q,i,j,r,d,h,y in cand:
    if i in ui or j in uj:continue
    ui.add(i);uj.add(j);m[i]=F[j];F[j]['m']=i;by['name' if r>=.62 else 'place']+=1
print('by name and place',by)
# same name, same district, same height or year, wherever the old list put it
F2=[o for o in F if 'm' not in o];N2=[i for i in range(len(P)) if i not in m];ix=C.defaultdict(list)
for o in F2:ix[o['s'],key(o['n'])].append(o)
c2=0
for i in N2:
    p=P[i]
    for o in ix.get((p['s'],key(p['dm_name'])),[]):
        if 'm' in o:continue
        h=o['h'] and abs((p['ht_found'] or 0)-o['h'])<=max(.8,.06*o['h']);y=o['a'] and p['cmp_year'] and abs(o['a']-p['cmp_year'])<=1
        if h and y or (h or y) and len(ix[p['s'],key(p['dm_name'])])==1 and len(key(p['dm_name']))>4:m[i]=o;o['m']=i;c2+=1;break
print('by name and figures',c2);L=[o for o in O if 'm' not in o];print('old ones left',len(L),C.Counter(o['s'] for o in L).most_common(14),'high',sum(o['h']>=30 for o in L));print('new ones',len(P)-len(m))
print([(o['n'],o['s'],o['h'],o['a'],o['dt']) for o in sorted(L,key=lambda o:-o['h'])[:60]])
pickle.dump((P,O,{i:O.index(o) for i,o in m.items()}),open(B+'rv/ndm.pkl','wb'))
