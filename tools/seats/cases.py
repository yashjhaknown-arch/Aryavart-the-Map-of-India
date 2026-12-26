# towns that lie in the wrong seat: does moving them fit the voters better?
import pickle,pandas as pd,json,numpy as np,shapely,sys,re,collections
B='./';sys.argv=['x',B,B+'re12'];sys.path.insert(0,B)
from w10a import seats
PR,G=seats();G={p['i']:g for p,g in zip(PR,G)};N={p['i']:p['n'] for p in PR}
D=pd.read_pickle(B+'out12/doubt.pkl').set_index('i');ex={i:D.p[i]/D.r[i] if D.r[i] else np.nan for i in D.index}
for st,g in D.groupby('st'):# expected people = voters x state median
    m=np.median([p/e[1] for p,e in zip(g.p,g.el)])
    for i in g.index:ex[i]=D.el[i][1]*m
S=pickle.load(open(B+'out12/pt_n.pkl','rb'));T=pickle.load(open(B+'out12/ac_m.pkl','rb'))[2];TW=collections.defaultdict(dict)
for q,i,w in zip(T.q,T.i,T.w):TW[q][i]=w
rows=pickle.load(open(B+'out12/town1.pkl','rb'));W=pd.read_pickle(B+'out12/w1t.pkl');OK=[];NO=[]
L=lambda r:abs(np.log(max(r,.02)))
for st,n,kp,tv,c,inn,lies,_,km in rows:
    if len(c)>1:NO.append((st,n,'several seats'));continue
    y=c[0];w=TW.get(tv,{});out={x:kp*a for x,a in w.items() if x!=y and a>.02}
    if not out:NO.append((st,n,'already counted there'));continue
    if y not in ex or any(x not in ex for x in out):NO.append((st,n,'no voters'));continue
    before=L(D.p[y]/ex[y])+sum(L(D.p[x]/ex[x]) for x in out);after=L((D.p[y]+sum(out.values()))/ex[y])+sum(L((D.p[x]-v)/ex[x]) for x,v in out.items());ry=(D.p[y]+sum(out.values()))/ex[y]
    t=(st,n,kp,tv,y,N[y],round(D.p[y]/ex[y],2),'->',round(ry,2),[(x,N[x],round(D.p[x]/ex[x],2),round((D.p[x]-v)/ex[x],2)) for x,v in out.items()],km,round(before-after,2))
    (OK if after<before-.08 and ry<1.45 and all((D.p[x]-v)/ex[x]>.55 for x,v in out.items()) else NO).append(t)
print('accept',len(OK));[print(*t) for t in OK];print('\nreject',len(NO));[print(*t) for t in NO]
pickle.dump(OK,open(B+'out12/cases.pkl','wb'))
