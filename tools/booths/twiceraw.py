# twiceraw.py [KEY … -w]: booths that carry exactly the votes of the booth next to them (three candidates or more with votes, over 60 votes in all)
import pickle,glob,os,re,sys,numpy as np
from multiprocessing import Pool
D='work/booth/raw/'
def pairs(x):
    V=np.asarray(x['v']);
    if len(V)<2:return []
    s=V.sum(1);e=(V[1:]==V[:-1]).all(1)&(s[1:]>60)&((V[1:]>0).sum(1)>2);return (np.where(e)[0]+1).tolist()
def one(f):
    R=pickle.load(open(f,'rb'));L=[(x['n'],pairs(x),len(x['b']),x) for x in R];L=[l for l in L if l[1]]
    return os.path.basename(f)[:-5],sum(len(l[1]) for l in L),sum(len(x['b']) for x in R),[(n,len(p),b,[(x['b'][i-1][0],x['b'][i][0],int(np.asarray(x['v'])[i].sum())) for i in p[:2]]) for n,p,b,x in sorted(L,key=lambda l:-len(l[1]))[:3]]
if __name__=='__main__':
    w='-w' in sys.argv;K=[k for k in sys.argv[1:] if k!='-w'];F=[f for f in sorted(glob.glob(D+'??????*l.pkl')) if re.fullmatch(r'[a-z]{2}\d{4}v?l',os.path.basename(f)[:-4]) and (not K or os.path.basename(f)[:-5] in K)]
    with Pool(3) as p:
        for k,n,t,s in p.map(one,F,chunksize=1):
            if n>1:print(k,n,'of',t,s)
