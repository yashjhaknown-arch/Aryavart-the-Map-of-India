# data/trend.json: every state election and Lok Sabha election: turnout, margins, women, and per party [seats, % of votes, seats fought]
import pandas as pd,numpy as np,pickle,collections,json,re
src=open('code/v33.py').read();exec(re.search(r'NS=\{.*?\}',src,re.S)[0])
CD={k.replace('&','and'):v for k,v in NS.items()};CD.update({'Delhi':'dl','Jammu and Kashmir':'jk','Goa Daman and Diu':'ga','Madras':'MD','Mysore':'MY','Bombay':'BO','Hyderabad':'HY','Travancore Cochin':'TC','PEPSU':'PE','Sourastra':'SA','Madhya Bharat':'MB','Vindhya Pradesh':'VP','Bhopal':'BH','Ajmer':'AJ','Coorg':'CO','Pondicherry':'py','Orissa':'od','Uttaranchal':'uk','Andaman and Nicobar Islands':'an','Lakshadweep':'ld','Chandigarh':'ch','Bilaspur':'BI','Kutch':'KU','Dadra and Nagar Haveli':'DNH','Daman and Diu':'DD'})
code=lambda s:CD.get(s.replace('_',' ').replace('&','and').strip())
A,G=pickle.load(open('cands.pkl','rb'));out,T=pickle.load(open('trk.pkl','rb'));c=pickle.load(open('../out12/con12.pkl','rb'));p=pickle.load(open('../out/conp.pkl','rb'))
T=T.rename(columns={'Party':'party','Votes':'votes','Sex':'sex','Constituency_No':'ac_no'});T['won']=T.Position==1
def same(L,C,num):
    # the two tables shorten some parties differently: names are aligned through the first three candidates of every seat
    k={};D=collections.defaultdict(collections.Counter)
    for x in L:
        for q in x['c']:
            if q[2]>300:k[num(x),q[2]]=q[1]
    for n,v,pt in zip(C.ac_no,C.votes,C.party):
        if (n,v) in k:D[pt][k[n,v]]+=1
    M={a:b.most_common(1)[0][0] for a,b in D.items() if b.most_common(1)[0][1]>=.7*sum(b.values())};C=C.copy();C['party']=C.party.map(lambda q:M.get(q,q));return C
def stats(L,C):
    s1=[x for x in L if x['s']==1];ok=[x for x in s1 if x['el']>0 and 0<x['vv']<=x['el'] and x['to']<=100]
    tu=sum((x['to'] or 100*x['vv']/x['el'])*x['el'] for x in ok)/max(1,sum(x['el'] for x in ok));mg=[100*(x['c'][0][2]-x['c'][1][2])/x['vv'] for x in s1 if len(x['c'])>1 and x['vv']>0 and x['c'][1][2]>0]
    seats=sum(x['s'] for x in L);won=collections.Counter(q[1] for x in L for q in x['c'][:x['s']]);C=C[C.party!='NOTA'];tot=C.votes.sum();v=100*C.groupby('party').votes.sum()/tot;f=C.groupby('party').ac_no.nunique()
    wom=C[C.sex=='F'];wb=int(wom.won.fillna(False).astype(bool).sum());sx=C.sex.notna().mean()
    P={q:[won.get(q,0),round(float(v.get(q,0)),1),int(f.get(q,0))] for q in set(won)|set(v[v>=1].index)};P=dict(sorted(P.items(),key=lambda k:(-k[1][0],-k[1][1])))
    miss=[q for q in won if q not in v.index]
    big=max(range(len(mg)),key=lambda i:mg[i]) if mg else None
    return [seats,round(tu,1) if len(ok)>.6*len(s1) and s1 else 0,round(float(np.median(mg)),1) if mg else 0,sum(m<5 for m in mg),len(C),int(len(wom)) if sx>.8 else -1,wb if sx>.8 else -1,int(sum(x['el'] for x in L if x['el']>0)),P],miss
R={'ac':collections.defaultdict(list),'ls':collections.defaultdict(list)};ms=collections.Counter()
g=collections.defaultdict(list)
for x in c:
    if not x['by']:g[x['st'],x['y'],x['m'] if (x['st'],x['y'])==('Bihar',2005) else 0].append(x)
ga={k:v for k,v in A.groupby(['state','year'])};gt={k:v for k,v in T.groupby(['State_Name','Year'])}
for (s,y,m),L in sorted(g.items(),key=lambda k:(k[0][0],k[0][1],k[0][2])):
    sr,k=out[s.replace('_',' '),y];C=same(L,(ga if sr=='a' else gt)[k],lambda x:x['no']);r,mi=stats(L,C)
    for q in mi:ms[q,code(s)]+=1
    mm=collections.Counter(x['m'] for x in L).most_common(1)[0][0];R['ac'][code(s)].append([y,mm]+r)
print('winner parties absent from vote table',len(ms),ms.most_common(25));print('Bihar 2005',[ (r[0],r[1],r[2]) for r in R['ac']['br'] if r[0]==2005])
# Lok Sabha
LG={'Saurashtra':'Sourastra','Travancore-Cochin':'Travancore Cochin','Goa, Daman & Diu':'Goa','Goa Daman & Diu':'Goa','Goa, Daman and Diu':'Goa'};LS2={'MD':'tn','MY':'ka'}
print(sorted(z for z in G.state.unique() if not code(LG.get(z,z))))
gp=collections.defaultdict(list)
for x in p:
    if not x['by']:gp[x['y']].append(x)
G['ac_no']=G.state+G.pc_no.astype(str);yl={1952:1951};ms=collections.Counter()
G['yr']=G.year;tv={y:G[G.year==y].votes.sum() for y in G.year.unique()}
for y,L in sorted(gp.items()):
    C=G[G.year==yl.get(y,y)];print(y,len(L),round(C.votes.sum()/max(1,sum(max(0,x['vv']) for x in L)),3),end='; ')
    if y in(1985,1992):continue
    if y in(1984,1991):
        L=L+gp[1985 if y==1984 else 1992];C=pd.concat([C,G[G.year==(1985 if y==1984 else 1992)]])
    n2={};
    for x in L:n2[id(x)]=0
    C=C.copy();C['ac_no']=C.state.map(lambda z:LG.get(z,z)).map(code)+C.pc_no.astype(int).astype(str);C=same(L,C,lambda x:str(LS2.get(code(x['st'])) or code(x['st']))+str(x['no']))
    r,mi=stats(L,C);R['ls']['in'].append([y,0]+r)
    for q in mi:ms[q,y]+=1
    by=collections.defaultdict(list)
    for x in L:by[x['st']].append(x)
    print([s for s in by if not code(s)] or '',end='')
    for s,LL in by.items():
        if not code(s):continue
        k=code(s);nm={s.replace('_',' '),s.replace('_',' ').replace('&','and')};D=C[C.state.map(lambda z:code(LG.get(z,z)) in (k,LS2.get(k)))]
        if not len(D):print('no votes',s,y);continue
        R['ls'][k].append([y,0]+stats(LL,D)[0])
print();print('LS absent',ms.most_common(12));json.dump({k:dict(v) for k,v in R.items()},open('trend.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print(os.path.getsize('trend.json'),{k:[len(v),sum(len(x) for x in v.values())] for k,v in R.items()});print(R['ls']['in'][-1]);print(R['ac']['up'][-1]);print(R['ac']['br'][-1])
