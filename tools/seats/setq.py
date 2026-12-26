# new outlines + the facts of the live site; people, town share, religion mix and Lok Sabha sums from the villages inside the new outlines -> re13/data/seats.json
import pickle,json,collections,numpy as np,pandas as pd
B='./';o=json.load(open(B+'bak12s1/data/seats.json'));n=json.load(open(B+'out12/fix.topo.json'));R,ex,ST=pickle.load(open(B+'out12/p13.pkl','rb'));new=pickle.load(open(B+'out12/pt13.pkl','rb'));old=pickle.load(open(B+'out12/pt_n.pkl','rb'))
# --- shapes
A={g['properties']['i']:g for g in n['objects']['ac']['geometries']};PC={g['properties']['z']:g for g in n['objects']['pc']['geometries']};S={g['properties']['zz']:g for g in n['objects']['st']['geometries']};out=dict(type='Topology',transform=n['transform'],objects={},arcs=n['arcs'])
if n.get('bbox'):out['bbox']=n['bbox']
for k,M,f in(('ac',A,lambda p:p['i']),('pc',PC,lambda p:p['i'].replace('-ls-','-')),('st',S,lambda p:p['zz'])):
    G=[];miss=[]
    for g in o['objects'][k]['geometries']:
        q=M.get(f(g['properties'])) or (M.get(g['properties']['i']) if k=='pc' else None)
        if q is None or not q.get('type'):miss.append(f(g['properties']))
        G.append(dict(type=q['type'],arcs=q['arcs'],properties=dict(g['properties'])) if q and q.get('type') else dict(type=None,properties=dict(g['properties'])))
    out['objects'][k]=dict(type='GeometryCollection',geometries=G);print(k,len(G),'without shape',miss)
P={g['properties']['i']:g['properties'] for g in out['objects']['ac']['geometries']};L={g['properties']['i']:g['properties'] for g in out['objects']['pc']['geometries']};O={i:dict(p) for i,p in P.items()};OL={i:dict(p) for i,p in L.items()}
# --- people
D=pd.read_pickle(B+'out/cen.pkl');K=D.kp.fillna(0).to_dict()
import sys;sys.path.insert(0,B);import relab
AV={}
for i,p in O.items():
    if p.get('p') and p.get('v') is not None and abs(p['v'])<60:AV.setdefault(i.split('-')[0],[]).append(p['p']/(1+p['v']/100))
AV={k:float(np.median(v)) for k,v in AV.items()};SP=collections.Counter()
for q,l in new.items():
    if len(l)>1:
        z=sum(w for _,w in l)
        for i,w in l:
            if w/z<.93:SP[i]+=K.get(q,0)*w/z
GEO={'ap-53','ts-119','ar-49'};c=collections.Counter();kept=[]
for i,p in P.items():
    st=i.split('-')[0]
    if st not in ST or i not in R:continue
    s,town=R[i];r1=s/ex[i] if i in ex else None;r0=(p.get('p') or 0)/ex[i] if i in ex and p.get('p') else None;sh=SP[i]/max(1,s);far=r1 is not None and abs(np.log(r1))>np.log(1.35)
    small=st in('ar','mn')
    if far and r0 and abs(np.log(r1))>abs(np.log(r0))+.1 and i not in GEO and (sh>.4 or small):kept.append((i,p['n'],p['p'],s,round(r1,2),round(sh,2)));p['e']=1;c['kept']+=1;continue
    est=sh>.35 or (far and i not in GEO and sh>.15) or (small and far)
    c['new']+=1;c['est']+=est
    p.update(p=int(s),u=round(100*town/s,1),v=round(100*(s/AV[st]-1)));p.pop('e',None)
    if est:p['e']=1
print(dict(c),'estimated before',sum(1 for i,p in O.items() if p.get('e') and i.split('-')[0] in ST),'now',sum(1 for i,p in P.items() if p.get('e') and i.split('-')[0] in ST));print('kept',kept)
d=np.array([P[i]['p']/O[i]['p'] for i in P if P[i].get('p') and O[i].get('p')]);print('changed by more than 5%',(abs(d-1)>.05).sum(),'20%',(abs(d-1)>.2).sum())
# --- religion mix: by the seats the people came from
F=collections.defaultdict(collections.Counter)
for q,l in new.items():
    k=K.get(q,0)
    if not k:continue
    z=sum(w for _,w in l) or 1;a={i:w/z for i,w in l};l0=old.get(q)
    if not l0:
        for i,w in a.items():F[i][i]+=k*w
        continue
    z=sum(w for _,w in l0) or 1;b=collections.Counter()
    for i,w in l0:b[i]+=w/z
    if len(b)>1 and k>20000: # a town shared by several seats: other shares there are a better count, not other people
        for i,w in a.items():
            if i in b:F[i][i]+=k*w
            else:
                for x,v in b.items():F[i][x]+=k*w*v
        continue
    ga={i:a[i]-min(a[i],b.get(i,0)) for i in a};lo={i:b[i]-min(b[i],a.get(i,0)) for i in b};T=sum(lo.values())
    for i in a:
        F[i][i]+=k*min(a[i],b.get(i,0))
        if ga[i]>1e-9 and T>1e-9:
            for x,w in lo.items():F[i][x]+=k*ga[i]*w/T
m=0;big=[]
for i,p in P.items():
    if i.split('-')[0] not in ST or not F.get(i):continue
    w=[(np.array(O[x]['r'],float),v) for x,v in F[i].items() if x in O and O[x].get('r') and v>0]
    if not w:continue
    s=sum(v for _,v in w);r=sum(a*v for a,v in w)/s;r=[round(float(v),1) for v in r];r=[int(v) if v==0 else v for v in r];stay=F[i][i]/s
    if stay>.995:continue
    m+=1
    if O[i].get('r') and abs(r[0]-O[i]['r'][0])>12:big.append((i,p['n'],O[i]['r'][:3],r[:3],round(stay,2)))
    p['r']=r
print('religion mix changed',m,'by more than 12 points',len(big),big[:12])
# --- Lok Sabha
Q=collections.defaultdict(list)
for i,p in P.items():Q[i.split('-')[0]+'-ls-'+str(p['c'])].append(i)
la={}
for i,p in OL.items():
    if p.get('p') and p.get('v') is not None and p['v']>-60:la.setdefault(i.split('-')[0],[]).append(p['p']/(1+p['v']/100))
la={k:float(np.median(v)) for k,v in la.items()};k=0;b=[]
for i,v in Q.items():
    if i not in L or i.split('-')[0] not in ST:continue
    s=sum(P[a].get('p',0) or 0 for a in v);p=L[i]
    if not p.get('p'):continue
    if abs(s/p['p']-1)>.05:b.append((i,p['n'],p['p'],int(s)))
    p.update(p=int(s),v=round(100*(s/la[i.split('-')[0]]-1)));k+=1;w=[(np.array(P[a]['r'],float),P[a]['p']) for a in v if P[a].get('r') and P[a].get('p')]
    if w:p['r']=[round(float(x),1) for x in sum(r*q for r,q in w)/sum(q for _,q in w)]
print('Lok Sabha seats',k,'changed by more than 5%',len(b),b[:14])
json.dump(out,open(B+'re13/data/seats.json','w'),separators=(',',':'),ensure_ascii=False)
