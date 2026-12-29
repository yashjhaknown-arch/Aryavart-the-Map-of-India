# The columns of a sheet in the order of the ballot paper: recognised parties, registered parties, independents, each group by the alphabet of the state.
# Candidates whose names begin with the same letter form a block; inside a block the sums decide. Taken only if no candidate gets more votes than the official result has.
# order.py KEY [write] [-t: test against the names read by colnames.py]
import pickle,sys,glob,os,shutil,numpy as np,ballot
from scipy.optimize import linear_sum_assignment as LSA
B=ballot.B
def blocks(st,of):
    A=ballot.NAT|set(ballot.ST.get(st,'').split());key=ballot.keyer(st);g={}
    for c,o in enumerate(of):
        if o[1]=='NOTA':continue
        g.setdefault((0 if o[1] in A else 2 if o[1]=='IND' else 1,key(o[0])),[]).append(c)
    return [g[k] for k in sorted(g)]
def strict(st,d):
    of,T=d['of'],np.array(d['T'],float);O=np.array([c[2] for c in of],float);b=blocks(st,of)
    if sum(map(len,b))!=len(T):return None
    r=T.sum()/O.sum();m={};j=0
    for q in b:
        J=list(range(j,j+len(q)));j+=len(q);c=np.minimum(np.abs(T[J][:,None]-r*O[q][None,:])/np.sqrt(r*O[q][None,:]+30),60)+np.where(T[J][:,None]>O[q][None,:]*1.004+4,500,0)
        a,e=LSA(c);m.update({J[x]:q[y] for x,y in zip(a,e)})
    if any(T[i]>O[c]*1.004+4 for i,c in m.items()):return None
    big=[(i,c) for i,c in m.items() if O[c]>.05*O.sum()]
    if any(not .45<T[i]/O[c]/r<1.9 for i,c in big):return None
    return m
if __name__=='__main__':
    test='-t' in sys.argv;wr='write' in sys.argv
    for k in [a for a in sys.argv[1:] if a not in('-t','write')]:
        M=pickle.load(open(B+f'mt_{k}.pkl','rb'));N={}
        for f in glob.glob(B+f'nm_{k}_[0-9]*.pkl'):N.update(pickle.load(open(f,'rb')))
        n=u=ch=0;good=bad=gs=bs=0;L=[]
        for g,d in sorted(M.items(),key=lambda t:str(t[0])):
            if not d['map']:continue
            r=float(sum(d['T'])/max(1,sum(c[2] for c in d['of'])))
            if not .345<=r<=(.975 if not test else 1.02):continue
            o=N.get(g) or {};L0=lambda j,c:o[j][1][c] if j in o and o[j][1] else 0
            m=strict(k[:2],d);n+=1
            if not m:u+=1;continue
            if test:
                for j,c in m.items():
                    if j in o and o[j][1] and max(o[j][1])>=88:
                        t=o[j][1].index(max(o[j][1]));B5=d['of'][t][2]>.05*sum(q[2] for q in d['of']);x=t==c or o[j][1][c]>=88
                        if B5:good+=x;bad+=not x
                        else:gs+=x;bs+=not x
                continue
            # what the printed names have proven stays
            if any(L0(j,d['map'].get(j,0))>=70 and m[j]!=d['map'].get(j) for j in m):continue
            df=[j for j in m if m[j]!=d['map'].get(j)]
            if df:
                ch+=1;b=[j for j in df if d['of'][m[j]][2]>.05*sum(q[2] for q in d['of'])]
                if b:L.append((g,round(r,2),[(d['of'][d['map'][j]][0][:14] if j in d['map'] else '-','→',d['of'][m[j]][0][:14],int(d['T'][j])) for j in b]))
                d['map']=m
        print('==',k,'seats in part',n,'order cannot be applied',u,*(('big right',good,'wrong',bad,'small right',gs,'wrong',bs) if test else ('changed',ch,'of them bigger ones',len(L))))
        for x in L:print('  ',*x)
        if wr:
            if not os.path.exists(B+f'mt_{k}_0.pkl'):shutil.copy(B+f'mt_{k}.pkl',B+f'mt_{k}_0.pkl')
            pickle.dump(M,open(B+f'mt_{k}.pkl','wb'),4)
