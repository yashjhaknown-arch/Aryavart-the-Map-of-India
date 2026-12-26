# (1) population of the shifted city seats, only where the voters fit better; (2) mix of religions of changed seats; (3) Lok Sabha totals -> re13/data/seats.json
import pickle,json,collections,numpy as np,pandas as pd,sys
B='./';go='go' in sys.argv
c=pickle.load(open(B+'out12/pt_n.pkl','rb'));D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');K=D.kp.fillna(0).to_dict()
S=collections.Counter();U=collections.Counter()
for q,l in c.items():
    z=sum(w for _,w in l) or 1
    for i,w in l:
        S[i]+=K.get(q,0)*w/z
        if q>='800000':U[i]+=K.get(q,0)*w/z
t=json.load(open(B+'out12/seats_p1.json'));o=json.load(open(B+'re12/data/seats.json'));A=t['objects']['ac']['geometries'];P={g['properties']['i']:g['properties'] for g in A};O={g['properties']['i']:g['properties'] for g in o['objects']['ac']['geometries']};L={g['properties']['i']:g['properties'] for g in t['objects']['pc']['geometries']}
E=pd.read_pickle(B+'out12/doubt.pkl').set_index('i');ex={}
for st,g in E.groupby('st'):
    m=np.median([p/e[1] for p,e in zip(g.p,g.el)])
    for i in g.index:ex[i]=E.el[i][1]*m
AV={}
for i,p in O.items():
    if p.get('p') and p.get('v') is not None and abs(p['v'])<60:AV.setdefault(i.split('-')[0],[]).append(p['p']/(1+p['v']/100))
AV={k:float(np.median(v)) for k,v in AV.items()};T=pickle.load(open(B+'out12/fix.pkl','rb'));sh={'pb-115','mh-136','mh-137','up-84','mp-41','rj-153','mh-141'};near=sorted({i for i,v in T.items() if any(x in sh or x=='shift' for x in v)}|sh)
for i in near:
    a,b=P[i]['p']/ex[i],S[i]/ex[i];ok=i in('mp-40','mp-41','rj-152','rj-153');print(i,P[i]['n'],P[i]['p'],round(S[i]),'fit',round(a,2),'->',round(b,2),'CHANGE' if ok else '')
    if ok:
        p=P[i];p.update(p=int(round(S[i])),u=round(100*U[i]/S[i],1),v=round(100*(S[i]/AV[i.split('-')[0]]-1)));p.pop('e',None)
# mix of religions: what came over is taken with the mix of the seat it came from
n=0
for y,l in T.items():
    d=P[y]['p']-O[y]['p'];g=[x for x in l if x in P and O[x].get('r')]
    if d<=.01*O[y]['p'] or not g or not O[y].get('r'):continue
    w=np.array([max(1,O[x]['p']-P[x]['p']) for x in g],float);m=sum(np.array(O[x]['r'],float)*k for x,k in zip(g,w/w.sum()));r=(np.array(O[y]['r'],float)*O[y]['p']+m*d)/P[y]['p'];r=[round(float(v),1) for v in r];r=[int(v) if v==int(v) and v==0 else v for v in r];n+=1
    if abs(r[0]-O[y]['r'][0])>2:print('mix',y,P[y]['n'],O[y]['r'],'->',r)
    P[y]['r']=r
print('mixes',n)
# Lok Sabha seats
Q=collections.defaultdict(list)
for i,p in P.items():Q[i.split('-')[0]+'-ls-'+str(p['c'])].append(i)
ls=collections.defaultdict(list)
for i,p in L.items():ls[i.split('-')[0]].append(i)
bad=[(i,L[i].get('p',0),sum(O[a].get('p',0) or 0 for a in v)) for i,v in Q.items() if i in L and abs(L[i].get('p',0)/max(1,sum(O[a].get('p',0) or 0 for a in v))-1)>.002];print('LS seats whose old total differs from the sum of their seats',len(bad),bad[:5])
lav={}
for i,p in L.items():
    if p.get('p') and p.get('v') is not None and p['v']>-60:lav.setdefault(i.split('-')[0],[]).append(p['p']/(1+p['v']/100))
lav={k:float(np.median(v)) for k,v in lav.items()};k=0
for i,v in Q.items():
    if i not in L:print('no LS',i);continue
    s=sum(P[a].get('p',0) or 0 for a in v);p=L[i]
    if not p.get('p') or abs(s-p['p'])<1:continue
    k+=1;a=p['p'],p['v'];p.update(p=int(s),v=round(100*(s/lav[i.split('-')[0]]-1)))
    if any(a in T for a in v) and p.get('r'):
        w=[(np.array(P[a]['r'],float),P[a]['p']) for a in v if P[a].get('r') and P[a].get('p')];p['r']=[round(float(x),1) for x in sum(r*q for r,q in w)/sum(q for _,q in w)]
    print('LS',i,p['n'],a[0],'->',p['p'],'v',a[1],'->',p['v'])
print(k)
if go:json.dump(t,open(B+'re13/data/seats.json','w'),separators=(',',':'),ensure_ascii=False);print('saved')
