# reorder.py KEY … [-w]: columns whose votes belong to another candidate get the right name (only where the sheet is all but complete and the other order fits the official votes clearly better)
import sys;w='-w' in sys.argv;KS=[x for x in sys.argv[1:] if x!='-w'];sys.argv=['x'];sys.path.insert(0,__file__.rsplit('/',1)[0])
import swapraw as W,numpy as np,pickle,os
def fix(x,L,least,ind=False):
    I=[i for i,(c,t,q) in enumerate(L) if q is not None and q>=60 and (not ind or x['c'][i][1]=='Independent')]
    if len(I)<2:return None
    T=np.array([L[i][1] for i in I],float);O=np.array([L[i][2] for i in I],float);r=T.sum()/O.sum()
    if not least<=r<=1.012:return None
    C=W.cost(T,O);i,j=W.LSA(C-1.5*np.eye(len(I)));u,v=C.trace(),C[i,j].sum()# a tie stays as it is
    if v>u-3:return None
    return [(I[s],I[t]) for s,t in zip(i,j) if s!=t],round(float(u),1),round(float(v),1)
for k in KS:
    P={}
    for a,x,L in (W.seats if k[-1]=='v' else W.segs)(k):
        z=fix(x,L,.985,True) if k=='up2017v' else fix(x,L,.97)
        if z:P[a]=(z,[(L[s][0][:16],L[s][2],int(L[s][1]),'→',L[t][0][:16],L[t][2]) for s,t in z[0]])
    print(k,'seats',len(P),[(a,p[0][1:],p[1][:3]) for a,p in sorted(P.items(),key=lambda q:-max(c[1] for c in q[1][1]))[:4]])
    CL={int(x['n'].split('|')[-1]):[tuple(c) for c in x['c']] for x in pickle.load(open(W.D+f'booth/raw/{k}l.pkl','rb')) if x['n'].split('|')[-1].isdigit()} if P else {}
    if w and P:
        for d in('','pre/','bk3/'):
            for e in('','l'):
                f=W.D+f'booth/raw/{d}{k}{e}.pkl'
                if not os.path.exists(f):continue
                R=pickle.load(open(f,'rb'));n=0
                for x in R:
                    s=x['n'].split('|')[-1]
                    if s.isdigit() and int(s) in P:
                        if [tuple(c) for c in x['c']]!=CL[int(s)]:print('   other columns in',d+k+e,s);continue
                        old=list(x['c']);nw=list(old);m=dict((L0,L1) for L0,L1 in P[int(s)][0][0])
                        for a0,a1 in m.items():nw[a0]=old[a1]
                        x['c']=nw;n+=1
                pickle.dump(R,open(f,'wb'),4);print('  ',d+k+e,'seats changed',n)
