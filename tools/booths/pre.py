# pre.py: from the untouched tables (raw/bk3) to raw/pre: counting rounds and booths that stand twice go out, two seats with a second layout are put right
import pickle,glob,os,re,shutil,collections,numpy as np
from twice import twice
from const import const
B='work/booth/raw/';TOT=collections.Counter();OUT={}
ROUNDS={'up2022v':{'64','66','87','88','89','94','222','223','224'}}
for f in sorted(glob.glob(B+'*.pkl')):
    k=os.path.basename(f)[:-4]
    if not re.fullmatch(r'[a-z]{2}20\d\dv?',k):continue
    src=B+f'bk3/{k}.pkl'
    if not os.path.exists(src):shutil.copy(f,src)
    R=pickle.load(open(src,'rb'))
    if not isinstance(R,list):continue
    c=collections.Counter();N=[]
    for x in R:
        no=str(x['n']).split('|')[-1]
        if no in ROUNDS.get(k,()):c['seats of rounds']+=1;continue
        if not len(x.get('v',[])):N.append(x);continue
        x=dict(x);V=np.array(x['v'],int);keep=np.ones(len(V),bool);n=len(V)
        if k=='gj2009' and no in('140','149','151'):# the table of the counting rounds stood above the booths
            first=[r for r in range(len(V)) if V[r].sum()>2700 and r<30]
            if first:keep[first]=False;c['rounds']+=len(first)
        if k=='gj2009' and no in('142','145'):# from some page on: …, running number, …, Congress, BJP
            w=(V[:,4]>V[:,0]*3+20)&(V[:,3]>V[:,2]);U=np.zeros_like(V[w]);U[:,0]=V[w][:,4];U[:,1]=V[w][:,3];V[w]=U;c['second layout']+=int(w.sum())
        if k=='tn2016v' and no=='133':
            j=next(j for j,z in enumerate(x['c']) if z[0].startswith('Vengadash'));V=np.delete(V,j,1);x['c']=[z for i,z in enumerate(x['c']) if i!=j];c['running numbers']+=1
        cc=[j for j,u,h in const(V) if h>=.6]
        if cc:x['c']=[z for i,z in enumerate(x['c']) if i not in cc];V=np.delete(V,cc,1);c['serial numbers of candidates']+=len(cc)
        x['v']=V;o,num=twice(x);off=collections.Counter(a-b for a,b,_ in o)
        for a,b,why in o:
            if num[a]==num[b] and num[a] or a-b<=2 or off[a-b]>=3 or (V[a]>=3).sum()>=7:keep[a]=False;c['twice']+=1
        x['v']=V[keep].astype(np.int32)
        for key in('b','x','y','s'):
            if key in x and hasattr(x[key],'__len__') and len(x[key])==n:x[key]=[z for z,kk in zip(x[key],keep) if kk] if isinstance(x[key],list) else x[key][keep]
        assert len(x['b'])==len(x['v']),(k,x['n']);N.append(x)
    pickle.dump(N,open(B+f'pre/{k}.pkl','wb'),4);TOT.update(c)
    if c:OUT[k]=dict(c)
print({k:(v['twice'] if list(v)==['twice'] else v) for k,v in OUT.items()});print(dict(TOT))
