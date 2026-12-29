# typed sheets in which the two halves of a row stand at slightly different heights: the halves are laid together when they fill each other's gaps and the row adds up. joinrows.py KEY n,n → pair_KEY.pkl
import pickle,sys,os,copy
B='work/b14/';K=sys.argv[1];P=pickle.load(open(B+f'par_{K}.pkl','rb'));pf=B+f'pair_{K}.pkl';Q=pickle.load(open(pf,'rb')) if os.path.exists(pf) else {}
for n in map(int,sys.argv[2].split(',')):
    d=copy.deepcopy(P[n]);N,a,j=d['SH'][0][:3];L=sorted(d['bad'],key=lambda b:(b['p'],b['y']));used=set();new=[];T=d['B'][0]
    for i,b in enumerate(L):
        if i in used:continue
        for k in range(i+1,min(i+4,len(L))):
            c=L[k]
            if k in used or c['p']!=b['p'] or c['y']-b['y']>9:continue
            x,y=b['w'],c['w']
            if any(u is not None and v is not None for u,v in zip(x,y)):continue
            w=[u if u is not None else v for u,v in zip(x,y)]
            if any(v is None for v in w[a:j+1]) or sum(w[a:j])!=w[j]:continue
            r=copy.deepcopy(T);r.update(p=b['p'],y=(b['y']+c['y'])/2,h=[w[0]] if a else [],v=w[a:j],t=w[j],e=[v or 0 for v in w[j+1:]]);
            if 'ps' in r:r['ps']=w[0]
            if 'seq' in r:r['seq']=None
            new.append(r);used|={i,k};break
    q=d['B']+new;q.sort(key=lambda r:(r['p'],r['y']));d['B']=q;d['bad']=[b for i,b in enumerate(L) if i not in used];Q[n]=d
    s=[r['h'][0] for r in q if r['h']];print(n,'whole rows',len(P[n]['B']),'joined',len(new),'left',len(d['bad']),'numbers',s[:3],s[-2:],'twice',len(s)-len(set(s)))
    for b in d['bad'][:3]:print('    ',b['w'])
pickle.dump(Q,open(pf,'wb'),4)
