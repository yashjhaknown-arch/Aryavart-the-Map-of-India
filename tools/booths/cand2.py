# cand2.py YEAR: where do the booths hold more votes for a candidate than the machines counted in the whole seat?
import pickle,sys,collections,numpy as np
from odd import odd
B='work/booth/raw/';Y=sys.argv[1];C=pickle.load(open(B+f'cand{Y}.pkl','rb'));RAW={}
T=collections.Counter();big=[];pairs=[];rows=[]
for (st,p),d in sorted(C.items()):
    R=RAW.setdefault(st,pickle.load(open(B+f'{st}{Y}.pkl','rb')));of=d['of'];S=np.zeros(len(of))
    for q,n,s,m,k in d['seg']:
        v=np.array(R[q]['v'],float).sum(0)
        for j,i in m.items():S[i]+=v[j]
    G=np.array([c[2] for c in of],float);E=S-G;tot=G.sum();T['seats']+=1;share=S.sum()/tot;T['full']+=share>.995;T['cand']+=len(of)
    ex=[(i,int(E[i])) for i in range(len(of)) if E[i]>5+.002*G[i]];T['above']+=len(ex);T['clean seats']+=not ex
    for i,e in ex:
        if e>.004*tot:big.append((st,p,round(float(share),3),of[i][0][:18],int(S[i]),int(G[i]),[(of[j][0][:14],int(E[j])) for j in np.argsort(E)[:2]]))
    # votes of two candidates exchanged in one segment: the excess of one is the lack of the other
    for i,e in ex:
        for j in np.where(np.abs(E+e)<=3)[0]:
            if e>30:pairs.append((st,p,of[i][0][:16],of[j][0][:16],e))
    for q,n,s,m,k in d['seg']:
        for r,c,v,ref,sm,got in odd(R[q]):
            i=m.get(c)
            if i is None:continue
            rows.append((st,p,q,n,r,c,v,ref,sm,got,int(E[i]),'wrong' if E[i]>.4*v else 'right' if abs(E[i])<=max(5,.02*G[i]) else 'open'))
print(Y,dict(T),'large excess',len(big));[print('  ',*b) for b in big[:45]]
print('exchanged pairs',len(pairs),pairs[:14]);w=collections.Counter((r[-1],'big two gone' if r[9]<.34 else 'part') for r in rows);print('odd rows',len(rows),dict(w))
pickle.dump(rows,open(B+f'oddrows{Y}.pkl','wb'),4)
