# swapraw.py: in the finished booth files, seats whose columns fit the official votes better in another order (assembly elections)
import pickle,sys,glob,os,re,numpy as np
from scipy.optimize import linear_sum_assignment as LSA
D='work/';sys.path.insert(0,D+'b14');import off
STN=None
src=open(D+'b14/mt.py').read();
for l in src.splitlines():
    if re.match(r'STN(=|\.update|\[)',l):exec(l)
def nk(n):return ' '.join(sorted(w for w in re.split(r'[^a-z]+',str(n).lower()) if len(w)>1 and w not in('dr','adv','shri','smt','prof','md')))
def cost(T,O):# more booth votes than the final result cannot be
    d=T[:,None]-O[None,:];return np.where(d>0,3*d,-d)/np.sqrt(O[None,:]+30)
def seats(k):
    st,Y=k[:2],int(k[2:6]);R=pickle.load(open(D+f'booth/raw/{k}l.pkl','rb'))
    for x in R:
        a=int(x['n'].split('|')[-1]) if x['n'].split('|')[-1].isdigit() else None;o=off.AE.get((STN.get(st,st),Y,a,'0'))
        if not o or not len(x['v']):continue
        nn=[nk(c[0]) for c in o if c[1]!='NOTA'];O={nk(c[0]):c[2] for c in o if c[1]!='NOTA' and nn.count(nk(c[0]))==1 and not c[0].startswith('Other cand')};V=np.asarray(x['v']).sum(0);rn=[c[0] for c in x['c']];yield a,x,[(c[0],V[i],O.get(nk(c[0])) if rn.count(c[0])==1 else None) for i,c in enumerate(x['c'])]
import json;LS={i:c for i,n,c,*_ in json.load(open(D+'booth/acpoly.json'))};LS['wb-84'],LS['wb-85']=13,12
def segs(k):# Lok Sabha: the segments of a constituency together
    st,Y=k[:2],int(k[2:6]);R=pickle.load(open(D+f'booth/raw/{k}l.pkl','rb'));G={}
    for x in R:
        n=x['n'].split('|')[-1];g=LS.get(f'{st}-{int(n)}') if n.isdigit() else None
        if g is None or not len(x['v']):continue
        t=G.setdefault(g,{});V=np.asarray(x['v']).sum(0);rn=[c[0] for c in x['c']]
        for i,c in enumerate(x['c']):
            if rn.count(c[0])==1:t[c[0]]=t.get(c[0],0)+int(V[i])
    for g,t in G.items():
        o=off.GE.get((STN.get(st,st),Y,g,'0'))
        if not o:continue
        nn=[nk(c[0]) for c in o];O={nk(c[0]):c[2] for c in o if c[1]!='NOTA' and nn.count(nk(c[0]))==1};yield g,None,[(n,v,O.get(nk(n))) for n,v in t.items()]
if __name__=='__main__':
    for f in sorted(glob.glob(D+'booth/raw/??????*l.pkl')):
        k=os.path.basename(f)[:-5]
        if not re.fullmatch(r'[a-z]{2}\d{4}v?',k) or (sys.argv[1:] and k not in sys.argv[1:]) or k[:2] not in STN:continue
        n=0;W=[];hi=0;H=[]
        for a,x,L in (seats if k[-1]=='v' else segs)(k):
            Q=[(c,int(t),q) for c,t,q in L if q is not None and q>=300]
            if len(Q)<2:continue
            n+=1;T=np.array([q[1] for q in Q],float);O=np.array([q[2] for q in Q],float)
            if T.sum()<.85*O.sum():continue
            C=cost(T,O);i,j=LSA(C);u=C.trace();v=C[i,j].sum()
            if (T>O*1.01+30).any():hi+=1;H+=[(a,Q[z][0][:14],Q[z][2],Q[z][1]) for z in np.where(T>O*1.01+30)[0]][:2]
            if v<u-3 and any(a2!=b2 for a2,b2 in zip(i,j)):W.append((a,round(float(u),1),round(float(v),1),[(Q[a2][0][:14],Q[a2][2],Q[a2][1],'→',Q[b2][0][:14]) for a2,b2 in zip(i,j) if a2!=b2][:3]))
        if W or hi:print(k,'seats',n,'too many votes',hi,'other order fits better',len(W),str(H[:4])[:230],str(sorted(W,key=lambda w:w[2]-w[1])[:3])[:330])
