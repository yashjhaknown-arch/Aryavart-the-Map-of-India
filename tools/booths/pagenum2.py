# pagenum2.py: the turned rows that pagenum.py could not find in the finished files, because a cell of theirs had been emptied or the row taken out: put right, or back in (then l2.py gives the place)
import pickle,os,shutil,numpy as np
from scipy.optimize import linear_sum_assignment as LSA
B='work/';D=B+'b14/';R=B+'booth/raw/';BK=B+'n75/bk_names/'
import sys;L=dict(kl21=('kl2021v',[(126,25),(135,32),(139,27),(62,30)]),ml23=('ml2023v',[(32,26),(35,26),(35,53),(36,47)]))
L['kl26']=('kl2026v',[(1,61),(3,47)])
for k,(rk,F) in L.items():
    P=pickle.load(open(D+f'par_{k}.pkl','rb'))
    for p in (rk+'.pkl',rk+'l.pkl'):
        X=pickle.load(open(R+p,'rb'));o=[]
        for a,i in F:
            x=[z for z in X if z['n'].split('|')[-1]==str(a)][0];V=np.asarray(x['v']);T=np.array([[z or 0 for z in b['v']] for b in P[a]['B']]);S=T.sum(0);C=np.abs(V.sum(0)[:,None]-S[None,:]).astype(float)
            c,g=LSA(C);g=g[np.argsort(c)];b=P[a]['B'][i];new=T[i][g].copy()
            if T.shape[1]>V.shape[1]:new[-1]=T[i].sum()-new[:-1].sum()# the last column of the file holds all the others together
            no=str(b.get('ps'));j=[q for q in range(len(V)) if str(x['b'][q][0])==no]
            if len(g)!=V.shape[1]:o.append((a,no,'columns'));continue
            if len(j)==1:
                if list(V[j[0]])==list(new):continue
                o.append((a,no,list(map(int,V[j[0]])),'→',list(map(int,new))));V[j[0]]=new;x['v']=V if isinstance(x['v'],np.ndarray) else [type(x['v'][0])(r) for r in V]
            elif not j and p==rk+'.pkl':
                q=[int(n) if (n:=str(z[0])).isdigit() else -1 for z in x['b']];at=next((h for h,n in enumerate(q) if n>int(no)),len(q));nb=(type(x['b'][0]))([type(x['b'][0][0])(b.get('ps'))]+[None]*(len(x['b'][0])-1)) if isinstance(x['b'][0],(tuple,list)) else x['b'][0]
                o.append((a,no,'back in at',at,list(map(int,new))));x['b']=list(x['b'][:at])+[nb]+list(x['b'][at:]);x['v']=np.insert(V,at,new,0) if isinstance(x['v'],np.ndarray) else list(x['v'][:at])+[new]+list(x['v'][at:])
            else:o.append((a,no,'rows',len(j)))
        print(p,*o,sep='\n   ')
        if '-w' in sys.argv:
            b=BK+p.replace('/','_')
            if not os.path.exists(b):shutil.copy(R+p,b)
            pickle.dump(X,open(R+p,'wb'))
