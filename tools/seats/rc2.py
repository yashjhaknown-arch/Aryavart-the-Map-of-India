# rc2.py : people per seat from whole villages and shared towns -> out12/pt13.pkl, out12/p13.pkl {seat:(people, townspeople, estimated)}
import sys,pickle,json,os,collections,numpy as np,pandas as pd
B='./';o=pickle.load(open(B+'out12/pt_n.pkl','rb'));D=pd.read_pickle(B+'out/cen.pkl');D=D[~D.index.duplicated()] if D.index.name=='tv' or 'tv' not in D else D.drop_duplicates('tv').set_index('tv');K=D.kp.fillna(0).copy();sys.path.insert(0,B);import relab;[K.__setitem__(q,v) for q,v in relab.PEOPLE.items()];K=K.to_dict()
t=json.load(open(B+'re13/data/seats.json'));A=t['objects']['ac']['geometries'];P={g['properties']['i']:g['properties'] for g in A};n={}
for f in sorted(os.listdir(B+'out12/rd')):
    if f.endswith('_p.pkl') and os.path.exists(B+'out12/rd/'+f[:2]+'_g.pkl'):n.update(pickle.load(open(B+'out12/rd/'+f,'rb')))
ST={i.split('-')[0] for l in n.values() for i,_ in l};c={q:l for q,l in o.items() if l and l[0][0].split('-')[0] not in ST};print('old places',len(o),'kept from before',len(c),'new',len(n));c.update(n);lost=[q for q in o if q not in c and K.get(q,0)>0];print('people-places without a seat now',len(lost),sum(K[q] for q in lost),lost[:8])
for q in lost:c[q]=o[q]
E=pd.read_pickle(B+'out12/doubt.pkl').set_index('i');rat=collections.defaultdict(list)
def tot(c):
    S=collections.Counter();U=collections.Counter()
    for q,l in c.items():
        k=K.get(q,0)
        if not k:continue
        z=sum(w for _,w in l) or 1
        for i,w in l:
            S[i]+=k*w/z
            if q>='800000':U[i]+=k*w/z
    return S,U
So,_=tot(o);S,U=tot(c)
# people a seat should have: its voters x the people per voter of the seats around it (state median)
ex={}
for st,g in E.groupby('st'):
    m=np.median([S[i]/e[1] for i,e in zip(g.index,g.el) if S[i]>0 and e and e[1]>0])
    for i in g.index:
        if E.el[i] and E.el[i][1]>0:ex[i]=E.el[i][1]*m
def fit(S,name):
    r=np.array([S[i]/ex[i] for i in ex if i.split('-')[0] in ST and S[i]>0]);l=np.abs(np.log(r));print(name,'n',len(r),'median error %',round(100*(np.exp(np.median(l))-1),1),'within 10%',round((l<np.log(1.1)).mean(),3),'25%',round((l<np.log(1.25)).mean(),3),'worse than x1.6',int((l>np.log(1.6)).sum()))
fit({i:p.get('p') or 0 for i,p in P.items()},'on the site now');fit(S,'new, towns by stations')
# shared towns: move the split towards what the voters say
M=[(q,l) for q,l in c.items() if len(l)>1 and K.get(q,0)>0];W=[np.array([w for _,w in l],float)/sum(w for _,w in l) for _,l in M];ix=[[i for i,_ in l] for _,l in M];pk=[K[q] for q,_ in M];base=S.copy()
for (q,l),w,i_,k in zip(M,W,ix,pk):
    for i,a in zip(i_,w):base[i]-=k*a
W0=[w.copy() for w in W]
for _ in range(30):
    T=base.copy()
    for w,i_,k in zip(W,ix,pk):
        for i,a in zip(i_,w):T[i]+=k*a
    f={i:float(np.clip(ex[i]/max(T[i],1),.7,1.4))**.5 if i in ex else 1. for i in {a for b in ix for a in b}}
    for j,(w,w0,i_,k) in enumerate(zip(W,W0,ix,pk)):
        big=k>60000;v=w*np.array([f[i] for i in i_]);v=np.clip(v/v.sum(),w0*(.4 if big else .8),w0*(2.5 if big else 1.25));W[j]=v/v.sum()
for (q,l),w,i_ in zip(M,W,ix):c[q]=[(i,round(float(a),4)) for i,a in zip(i_,w)]
S,U=tot(c);fit(S,'new, towns also by voters');R={i:(int(round(S[i])),U[i]) for i in S}
pickle.dump(c,open(B+'out12/pt13.pkl','wb'));pickle.dump((R,ex,ST),open(B+'out12/p13.pkl','wb'))
r=sorted(((S[i]/ex[i],i,P[i]['n'],int(S[i]),P[i].get('p')) for i in ex if i.split('-')[0] in ST));print('lowest',[(round(x[0],2),*x[1:]) for x in r[:26]]);print('highest',[(round(x[0],2),*x[1:]) for x in r[-24:]])
for st in sorted(ST):
    a=sum(p.get('p') or 0 for i,p in P.items() if i.split('-')[0]==st);b=sum(S[i] for i in P if i.split('-')[0]==st)
    if abs(a/b-1)>.004:print('state total',st,a,round(b),round(a/b,4))
print('no people',[i for i in P if i.split('-')[0] in ST and S[i]<2000])
