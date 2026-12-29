# copies with misread digits: booths of two seats of one Lok Sabha seat in which at least two larger numbers are the same
import pickle,glob,re,os,sys,json,collections,numpy as np
from rapidfuzz import fuzz
B='work/booth/raw/';AP=json.load(open(B+'../acpoly.json'));a,b=map(int,sys.argv[1].split('/'));nz=lambda s:re.sub('[^a-z]','',s.split('|')[0].lower())
F=sorted(f for f in glob.glob(B+'*.pkl') if re.fullmatch(r'[a-z]{2}20(09|14|19|24)',os.path.basename(f)[:-4]))
for f in F[a::b]:
    k=os.path.basename(f)[:-4];st=k[:2];R=pickle.load(open(f,'rb'));G=collections.defaultdict(list)
    if not isinstance(R,list):continue
    for x in R:
        m=re.search(r'\|(\d+)$',x['n']);q=next(((i,c) for i,n,c,*_ in AP if m and i==f'{st}-{m[1]}'),None) or max(((fuzz.ratio(nz(x['n']),nz(n)),(i,c)) for i,n,c,*_ in AP if i[:3]==st+'-'),default=(0,(None,None)))[1];G[q[1]].append(x)
    for g,L in G.items():
        D=[]
        for x in L:
            V=np.array(x['v'],int);D.append((x['n'],V,{(int(q) if str(q).isdigit() else None):i for i,q in enumerate(b[0] for b in x['b'])}))
        for i in range(len(D)):
            for j in range(i):
                X,Y=D[i][1],D[j][1];c=min(X.shape[1],Y.shape[1]);best=0;h=0
                N=[(p,D[j][2][n]) for n,p in D[i][2].items() if n is not None and n in D[j][2]]
                for P in (N,[(p,p) for p in range(min(len(X),len(Y)))]):
                    if len(P)<15:continue
                    u=X[[p for p,_ in P]][:,:c];v=Y[[q for _,q in P]][:,:c];s=((u==v)&(u>19)).sum(1);h=max(h,int((s>=2).sum()))
                if h>=8:print(k,D[j][0],len(Y),D[i][0],len(X),'booths alike',h)
