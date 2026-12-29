# fixls.py YEAR PART/PARTS → raw/fix<YEAR>_<part>.pkl: rows to move or to leave out and columns to exchange. Every step must take away votes that a candidate has above the official machine votes of the whole seat.
import pickle,sys,collections,numpy as np,slip
from slip import forced
from serial import runs
B='work/booth/raw/';import os;SRC=os.environ.get('SRC','');Y=sys.argv[1];OLD=not Y.isdigit()
if OLD:a=0;b=1;C={('',p):d for p,d in pickle.load(open(B+'candv.pkl','rb'))[Y].items()}
else:a,b=map(int,sys.argv[2].split('/'));C=pickle.load(open(B+f'cand{Y}.pkl','rb'))
cnt=collections.Counter(k[0] for k in C);ST=sorted(cnt,key=lambda s:-cnt[s])[a::b];T=collections.Counter();ACT=collections.defaultdict(dict);SW=[];REST=[];NAMES={};GONE={}
def run(st,p,d,R):
    G=np.array([c[2] for c in d['of']],float);n=len(G);tol=G*.002+5;L=[]
    for q,nm,sc,m,k in d['seg']:
        V=np.array(R[q]['v'],int);ix=np.array([m.get(j,-1) for j in range(V.shape[1])]);L.append([q,nm,V.copy(),ix])
    def vec(row,ix):
        o=np.zeros(n);np.add.at(o,ix[ix>=0],row[ix>=0]);return o
    RANK=RK# columns by rank, not as on the sheet
    for q,nm,V,ix in L:
        if RANK:break
        cs=V.cumsum(1)-V
        for r,j in zip(*np.where((V>=60)&(V==cs))):
            if (V[r,:j]>0).sum()<2 or not V[r,j] or ix[j]<0 or G[ix[j]]>.03*G.sum():continue# with a big party this happens by chance
            V[r,j:]=0;ACT[(st,q)][int(r)]=V[r].tolist();T['totals cut off']+=1
        po=np.where(ix>=0,G[ix],0)/G.sum()+1e-4;po=po/po.sum();done=set()
        for j in range(V.shape[1]):# running numbers instead of votes
            for a1,b1 in runs(V[:,j]):
                if V[b1,j]-V[a1,j]<11:continue
                for r in range(a1,b1+1):
                    if r in done:continue
                    done.add(r);u,lo=forced(V[r],j,po);out=lo>.02 or u.sum()<60;V[r]=0 if out else u;ACT[(st,q)][r]=None if out else u.tolist();T['running numbers']+=1
        top=np.argsort(-po)[:3]
        if po[top].sum()>.6:# the second page of a sheet, taken for booths of its own
            for r in range(len(V)):
                t=V[r].sum()
                if t>25 and V[r,top].sum()<.1*t and V[r].max()<.4*t:V[r]=0;ACT[(st,q)][r]=None;T['not a booth']+=1
    S0=sum((vec(np.array(R[q]['v'],int).sum(0),ix) for q,nm,V,ix in L),np.zeros(n));S=sum((vec(V.sum(0),ix) for q,nm,V,ix in L),np.zeros(n));ex=lambda S:np.maximum(S-G-tol,0).sum();e0=ex(S);T['before']+=int(ex(S0));T['after totals']+=int(e0)
    if e0<30:T['clean']+=1;T['after']+=int(e0);return
    # 1. rows that have slipped
    c=[]
    for w,(q,nm,V,ix) in enumerate(L):
        if V.max(initial=0)>4000:continue
        po=np.where(ix>=0,G[ix],0)/G.sum()+1e-4;U,K,g,lo=slip.fix(V,T1=10.,P0=po/po.sum(),cell=RANK)
        for r in np.where(K>0)[0]:
            out=K[r]==9 or lo[r]>.02;new=None if out else U[r];D=(vec(U[r],ix) if K[r]!=9 else np.zeros(n))-vec(V[r],ix);c.append((float(g[r]),w,int(r),new,D,out,vec(V[r],ix)))
    c.sort(key=lambda t:-t[0]);acc=set()
    for rnd in(.5,.3):
        for g,w,r,new,D,out,v in c:
            if (w,r) in acc:continue
            leave=np.maximum(-D,0).sum();cut=ex(S)-ex(S+D)
            if leave>0 and cut>=rnd*leave*(.7 if g>25 else 1) and cut>15:
                S=S+(D if not out else -v);acc.add((w,r));ACT[(st,L[w][0])][r]=None if out else new.tolist();T['left out' if out else 'moved']+=1
    for (w,r) in acc:
        q,nm,V,ix=L[w];new=ACT[(st,q)][r];V[r]=0 if new is None else np.array(new)
    drop={(w,r) for w,r in acc if ACT[(st,L[w][0])][r] is None}
    # 2. whole columns under the wrong name in one part of the seat: names are exchanged (also with a candidate who has no column there) or moved along by one, as long as the sums of the seat come nearer to the official ones
    full=min(1.,S.sum()/G.sum());w0=1. if full>.985 else .15
    F=lambda S:float(np.maximum(S-G-tol,0).sum()+w0*np.maximum(G-S-tol,0).sum())
    segs=[]
    for q,nm,V,ix in L:
        s0=V.sum(0).astype(float);miss=[c for c in range(n) if c not in set(ix.tolist())];segs.append([np.concatenate([s0,np.zeros(len(miss))]),np.concatenate([ix,np.array(miss,int)]),V.shape[1]])
    gs=G/G.sum();okn=lambda v,tot,c:v<=tot*max(5*gs[c],gs[c]+.003) and v>=tot*gs[c]/8-20
    f0=F(S)
    for _ in range(80):
        E=S-G;hot=[c for c in range(n) if E[c]>max(40,.004*G[c])]
        if not hot:break
        best=(0,)
        for w,(s0,ix,mm) in enumerate(segs):
            pos={c:j for j,c in enumerate(ix.tolist()) if c>=0}
            for c in hot:
                j=pos.get(c)
                if j is None or s0[j]<30:continue
                for j2 in range(len(s0)):
                    c2=ix[j2]
                    if j2==j or c2<0 or s0[j2]>=s0[j] or s0[j]-s0[j2]<60 or not okn(s0[j],s0.sum(),c2):continue
                    df=s0[j]-s0[j2];S2=S.copy();S2[c]-=df;S2[c2]+=df;g=f0-F(S2)
                    if g>best[0] and g>=max(40,.55*df*(1+w0)):best=(g,w,'x',j,j2,S2)
            # the names moved along by one between two columns
            m0=len(R[L[w][0]]['c'])
            for a1 in (() if RANK else range(mm-2)):
                for b1 in range(a1+2,mm):
                    for sg in(1,-1):
                        ii=ix.copy();blk=ix[a1:b1+1];ii[a1:b1+1]=np.roll(blk,sg)
                        if (ii<0).any() or any(not okn(s0[t],s0.sum(),ii[t]) for t in range(a1,b1+1)):continue
                        S2=S.copy();np.add.at(S2,ix[a1:b1+1],-s0[a1:b1+1]);np.add.at(S2,ii[a1:b1+1],s0[a1:b1+1]);g=f0-F(S2);mv=np.abs(S2-S).sum()/2
                        if g>best[0]*1.15 and g>=max(60,.6*mv*(1+w0)):best=(g,w,'r',a1,b1*sg,S2)
        if best[0]<=0:break
        g,w,k,j,j2,S2=best;s0,ix,mm=segs[w]
        if k=='x':ix[[j,j2]]=ix[[j2,j]]
        else:
            a1,b1,sg=j,abs(j2),1 if j2>0 else -1;ix[a1:b1+1]=np.roll(ix[a1:b1+1],sg)
        S=S2;f0=F(S);T['columns']+=1;SW.append((st,p,L[w][0],L[w][1],k,j,j2,round(g),round(full,3)))
    for w,(s0,ix,mm) in enumerate(segs):
        if (ix[:mm]!=L[w][3]).any():NAMES[(st,L[w][0])]=[(j,d['of'][c][0],d['of'][c][1]) for j,c in enumerate(ix[:mm]) if c!=L[w][3][j]];L[w][3]=ix[:mm].copy()
    # 3. single numbers that stand under a small candidate and are more than they had in the whole seat
    off_=np.zeros(n,bool)
    for _ in range(600):
        E=np.where(off_,-1,S-G-tol);i=int(E.argmax())
        if E[i]<40:break
        best=None
        for w,(q,nm,V,ix) in enumerate(L):
            j=np.where(ix==i)[0]
            if not len(j):continue
            col=V[:,j[0]].astype(float);sm=np.maximum(V.sum(1),1);p0=max(G[i]/G.sum(),1e-4)
            for r in np.argsort(-col)[:6]:
                if (w,int(r)) in drop or col[r]<40 or col[r]>E[i]*1.25+15:continue
                sc=col[r]/sm[r]/p0
                if col[r]>.12*sm[r] and sc>8 and (best is None or col[r]*min(sc,60)>best[0]):best=(col[r]*min(sc,60),w,int(r))
        if not best:off_[i]=True;continue
        _,w,r=best;q,nm,V,ix=L[w];S=S-vec(V[r],ix);drop.add((w,r));ACT[(st,q)][r]=None;T['left out for one number']+=1
    for _ in range(40):
        E=S-G;best=(0,)
        for i in np.where(E>np.maximum(60,.02*G))[0]:
            for w,(q,nm,V,ix) in enumerate(L):
                j=np.where(ix==i)[0]
                if not len(j) or (st,q,int(j[0])) in GONE:continue
                j=int(j[0]);keep=[r for r in range(len(V)) if (w,r) not in drop];v=V[keep,j].sum();t=V[keep].sum()
                if v>=60 and v>6*gs[i]*t+30 and E[i]>=.4*v and v*min(9,v/(gs[i]*t+1))>best[0]:best=(v*min(9,v/(gs[i]*t+1)),w,j,i,v)
        if not best[0]:break
        _,w,j,i,v=best;q,nm,V,ix=L[w];GONE[(st,q,j)]=(st,p,nm,d['of'][i][0],int(v),int(G[i]));S[i]-=v;V[:,j]=0;T['columns taken out']+=1
    T['after']+=int(ex(S));E=S-G
    for i in np.where(E>np.maximum(60,.01*G))[0]:REST.append((st,p,round(float(S.sum()/G.sum()),3),d['of'][i][0][:18],int(S[i]),int(G[i])))
RK=False
if OLD:
    R0=pickle.load(open(B+f'{SRC}{Y}.pkl','rb'));RK=np.mean([(np.diff(np.array(x['v'],int).sum(0))<=0).mean()>.93 for x in R0 if len(x.get('v',[]))])>.5
for st in ST:
    R=pickle.load(open(B+f'{SRC}{st}{Y}.pkl','rb'))
    for (s2,p),d in C.items():
        if s2==st:run(st,p,d,R)
pickle.dump((dict(ACT),SW,REST,NAMES,GONE),open(B+f'fix{Y}_{a}.pkl','wb'),4);print(Y,a,dict(T),'columns renamed in',len(NAMES),'parts','left over',len(REST))
