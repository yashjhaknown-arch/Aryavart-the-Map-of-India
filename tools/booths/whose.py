# is every sheet filed under the right seat? Order, size and party shares of the booths against another election of the same state: whose.py PART/PARTS → whose_PART.txt
import pickle,glob,re,os,sys,ast,json,collections,numpy as np
os.environ['OMP_NUM_THREADS']='1'
from rapidfuzz import fuzz
B='work/booth/raw/';AP=json.load(open(B+'../acpoly.json'));a,b=map(int,sys.argv[1].split('/'));LS={(i[:2],int(i.split('-')[1])):c for i,n,c,*_ in AP if i[2]=='-'}
nz=lambda s:re.sub('[^a-z]','',s.split('|')[0].lower())
PT=('Bharatiya Janata','Indian National','Samajwadi','Bahujan','Trinamool','Communist Party of India (M','Telugu Desam','Yuvajana','Telangana Rash','Shiromani','Aam Aadmi','Janata Dal (U','Rashtriya Janata','Dravida Munnetra','All India Anna','Biju Janata','Shiv','Nationalist')
def load(k):
    R=pickle.load(open(B+k+'.pkl','rb'));o={}
    for x in R:
        if len(x['b'])<25:continue
        m=re.search(r'\|(\d+)$',x['n']);n=int(m[1]) if m else None
        if n is None:
            q=max(((fuzz.ratio(nz(x['n']),nz(nm)),int(i.split('-')[1])) for i,nm,*_ in AP if i[:2]==k[:2] and i[2]=='-'),default=(0,0));n=q[1] if q[0]>=84 else None
        if n is None or n in o:continue
        c=x['c'] if not isinstance(x['c'],str) else ast.literal_eval(x['c']);V=np.array(x['v'],np.float32);t=V.sum(1);F=[np.log(np.maximum(t,50))];P={}
        for p in PT:
            i=next((i for i,q in enumerate(c) if len(q)>1 and p.lower() in str(q[1]).lower()),None)
            if i is not None and V[:,i].sum()>.06*t.sum():P[p]=V[:,i]/np.maximum(1,t)
        o[n]=(x['n'],F[0],P)
    return o
def z(v):
    s=v.std();return (v-v.mean())/(s if s>1e-6 else 1)
def win(F,w,st=1):
    n=len(F[0])-w+1;return np.array([np.concatenate([f[i:i+w] for f in F]) for i in range(0,n,st)],np.float32)
def score(x,y,w=8):
    ps=[p for p in x[2] if p in y[2]][:3];A=win([z(x[1])]+[z(x[2][p]) for p in ps],w,2);C=win([z(y[1])]+[z(y[2][p]) for p in ps],w)
    d=(A*A).sum(1)[:,None]+(C*C).sum(1)[None]-2*A@C.T;return float(np.sqrt(np.maximum(d.min(1),0)/A.shape[1]).mean())
K=sorted(os.path.basename(f)[:-4] for f in glob.glob(B+'*.pkl') if re.fullmatch(r'[a-z]{2}20\d\dv?',os.path.basename(f)[:-4]));by=collections.defaultdict(list)
for k in K:by[k[:2]].append(k)
def key(k):return int(k[2:6])+(.3 if k.endswith('v') else 0)
J=[]
for s,L in by.items():
    for k in L:
        o=[q for q in L if q!=k and not (s=='as' and (int(q[2:6])<2024)!=(int(k[2:6])<2024))]
        if o:J.append((k,sorted(o,key=lambda q:(abs(key(q)-key(k)),q))[:3]))
J=[j for j in J if not j[0].endswith('v')]
out=open(B+f'../whose_{a}.txt','w')
for k,O in J[a::b]:
    X=load(k);bad=[];ok=n=0
    for q in O:
        Y=load(q)
        if len(Y)<5:continue
        for m,x in X.items():
            if m not in Y:continue
            n+=1;r=sorted((score(x,y),j) for j,y in Y.items() if len(y[1])>=20 and LS.get((k[:2],j))==LS.get((k[:2],m)));own=next(s for s,j in r if j==m)
            if r[0][1]==m:ok+=1
            elif own-r[0][0]>.09 and r[0][0]<.62:bad.append((q,x[0],round(own,2),'→',Y[r[0][1]][0],round(r[0][0],2),len(x[1]),len(Y[m][1])))
        if n>40 and ok/n>.8:break
    print(k,'seats',len(X),'tests',n,'own seat fits best',ok,'suspect',len(bad),bad[:12],file=out,flush=True)
print('done',file=out)
