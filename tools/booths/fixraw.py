# fixraw.py YEAR: writes the corrections of fixls.py into raw/<state><YEAR>.pkl, always starting from the untouched copy in raw/bk3
import pickle,glob,os,shutil,sys,collections,numpy as np
B='work/booth/raw/';Y=sys.argv[1];ACT={};NN={};GG={}
for f in sorted(glob.glob(B+f'fix{Y}_?.pkl')):a,s,r,n,g=pickle.load(open(f,'rb'));ACT.update(a);NN.update(n);GG.update(g)
OLD=not Y.isdigit();C={('',p):d for p,d in pickle.load(open(B+'candv.pkl','rb'))[Y].items()} if OLD else pickle.load(open(B+f'cand{Y}.pkl','rb'));T=collections.Counter()
for st in sorted({k[0] for k in C}):
    src=B+f'pre/{st}{Y}.pkl'
    R=pickle.load(open(src,'rb'));spell={}
    for (s2,p),d in C.items():# how the source spells a candidate in the other parts of the seat
        if s2==st:
            for q,nm,sc,m,k in d['seg']:
                for j,i in m.items():spell.setdefault((p,d['of'][i][0],d['of'][i][1]),tuple(R[q]['c'][j]))
    seat={q:p for (s2,p),d in C.items() if s2==st for q,*_ in d['seg']};out=[]
    for q,x in enumerate(R):
        V=np.array(x['v'],int);a=ACT.get((st,q),{});c=[tuple(z) for z in x['c']];keep=np.ones(len(V),bool)
        for r,new in a.items():
            if new is None:keep[r]=False;T['rows out']+=1
            else:V[r]=new;T['rows put right']+=1
        for j,nm,pt in NN.get((st,q),[]):
            if ' '.join(c[j][0].lower().split())==nm and False:continue
            c[j]=spell.get((seat[q],nm,pt),(nm.title(),pt));T['names']+=1
        gone={j for s3,q3,j in GG if (s3,q3)==(st,q)}
        if Y=='2019' and x['n']=='Dindoshi':c[4]=c[1];gone.add(1);T['by hand']+=1
        if Y=='2019' and x['n']=='Saja':T['by hand']+=1;continue
        cols=[j for j in range(V.shape[1]) if j not in gone];T['columns out']+=len(gone);x=dict(x);x['c']=[c[j] for j in cols];x['v']=V[keep][:,cols].astype(np.int32);n0=len(keep);[x.__setitem__(kk,[z for z,k in zip(x[kk],keep) if k] if isinstance(x[kk],list) else x[kk][keep]) for kk in('b','x','y','s') if kk in x and hasattr(x[kk],'__len__') and len(x[kk])==n0];assert len(x['b'])==len(x['v']);out.append(x)
    pickle.dump(out,open(B+f'{st}{Y}.pkl','wb'),4)
if OLD and Y.endswith('v'):# a seat whose booths still have clearly more votes than the official result is left out
    R=pickle.load(open(B+f'{Y}.pkl','rb'));OVER=[];spare=[]
    for (_,p),d in C.items():
        q,nm,_1,m,_2=d['seg'][0];x=next((x for x in R if x['n']==nm),None)
        if x is None:continue
        G=np.array([c[2] for c in d['of']],float);S=np.zeros(len(G));nn=[' '.join(__import__('re').sub('[^a-z0-9 ]',' ',c[0].lower()).split()) for c in x['c']];s=np.array(x['v']).sum(0)
        used=set()
        for j,a in enumerate(nn):
            i=next((i for i,c in enumerate(d['of']) if c[0]==a and i not in used),m.get(j) if m.get(j) not in used else None)
            if i is not None:S[i]+=s[j];used.add(i)
        e=np.maximum(S-G*1.002-5,0).sum()/max(1,G.sum())
        if e>.03:OVER.append((nm,round(float(e),3)))
    R=[x for x in R if x['n'] not in {o[0] for o in OVER}];pickle.dump(R,open(B+f'{Y}.pkl','wb'),4);print('   left out',len(OVER),OVER)
print(Y,dict(T))
