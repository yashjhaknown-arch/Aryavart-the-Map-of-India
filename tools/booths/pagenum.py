# pagenum.py [-w]: the last line of a page stands under the words "Page 2 of 9". If the last candidate has just as many votes as the page has its number,
# the page number was taken for the first candidate's votes and every number of the row stood one column too far to the right. Such rows are turned back.
import sys,pickle,glob,os,re,shutil,collections,numpy as np
B='work/';D=B+'b14/';R=B+'booth/raw/';BK=B+'n75/bk_names/';W='-w' in sys.argv;os.makedirs(BK,exist_ok=True);tot=0
def rawkey(k):
    v=k.endswith('v');y=int(k[2:4]);return [k[:2]+str(2000+y)+('v' if v else ''),k[:2]+str(2000+y)+'v']
for f in sorted(glob.glob(D+'par_*.pkl')):
    k=os.path.basename(f)[4:-4]
    if not re.fullmatch(r'[a-z]{2}\d{2}v?',k):continue
    P=pickle.load(open(f,'rb'));F=[]
    for a,d in P.items():
        if not d or not d.get('B'):continue
        L=collections.Counter(len(b['e']) for b in d['B']).most_common(1)[0][0]
        for i,b in enumerate(d['B']):
            v,e=b['v'],b['e']
            last=i+1==len(d['B']) or d['B'][i+1]['p']!=b['p']
            if last and len(e)==L+1 and v and v[0]==b['p']+1 and e[0]==v[0] and len(v)>2:F.append((a,i,list(v),list(v[1:])+[e[0]]))
    if not F:continue
    # a true "2 votes, 2 rejected" looks alike: the turned row has to look more like the row before it
    G=[]
    for a,i,v,w in F:
        q=np.array([x or 0 for x in P[a]['B'][i-1]['v']],float) if i else None
        A=np.array([[x or 0 for x in b['v']] for b in P[a]['B'][max(0,i-6):i] if len(b['v'])==len(v)],float)
        if len(A)<2:continue
        m=A.mean(0);c=lambda x:float((np.array([z or 0 for z in x])*m).sum()/np.sqrt((np.array([z or 0 for z in x],float)**2).sum()*(m*m).sum()+1e-9))
        if c(w)>c(v)+.05:G.append((a,i,v,w))
    tot+=len(G);print(k,'rows',len(F),'to turn',len(G),[(a,i,v[:4],w[:4]) for a,i,v,w in G[:4]],flush=True)
    if not W or not G:continue
    M=pickle.load(open(D+f'mt_{k}.pkl','rb')) if os.path.exists(D+f'mt_{k}.pkl') else {}
    rk=[x for x in rawkey(k) if os.path.exists(R+x+'l.pkl')]
    if not M or not rk:print('   no finished file',rk);continue
    rk=rk[0]
    for p in (rk+'.pkl',rk+'l.pkl','bk3/'+rk+'.pkl','pre/'+rk+'.pkl'):
        if not os.path.exists(R+p):continue
        X=pickle.load(open(R+p,'rb'));n=0
        for a,i,v,w in G:
            x=[z for z in X if z['n'].split('|')[-1]==str(a)] or [z for z in X if str(z.get('ac','')).split('-')[-1]==str(a)]
            if len(x)!=1 or a not in M:continue
            x=x[0];V=x['v'];s=sorted(z or 0 for z in v);h=[j for j,r in enumerate(V) if sum(map(int,r))==sum(s)]
            m=M[a]['map'];T=np.array([[z or 0 for z in b['v']]+[0]*(len(v)-len(b['v'])) for b in P[a]['B']]);S=T.sum(0)
            # which column of the table stands in which column of the file: by the numbers of the other rows
            Q=np.array([list(map(int,r)) for r in V]);nq=Q.shape[1]
            for j in h:
                src=[]
                for c in range(nq):
                    e=[np.abs(np.sort(Q[:,c])[-min(len(Q),len(T)):]-np.sort(T[:,g])[-min(len(Q),len(T)):]).sum() for g in range(T.shape[1])];src.append(int(np.argmin(e)) if min(e)<=.02*max(50,Q[:,c].sum()) else -1)
                if [int(z) for z in Q[j]]==[(v[g] or 0) if g>=0 else int(Q[j][c]) for c,g in enumerate(src)] and max(src)>=0:
                    o=[g for g in range(len(v)) if g not in src];new=[(w[g] or 0) if g>=0 else None for g in src];r=sum(z or 0 for z in w)-sum(z for z in new if z is not None)
                    if None in new:
                        if new.count(None)!=1:break
                        new[new.index(None)]=r
                    elif r:break
                    V[j]=np.array(new,dtype=V.dtype) if isinstance(V,np.ndarray) else type(V[j])(new);n+=1;break
        if n:
            b=BK+p.replace('/','_')
            if not os.path.exists(b):shutil.copy(R+p,b)
            pickle.dump(X,open(R+p,'wb'))
        print('   ',p,'turned',n,'of',len(G),flush=True)
    for a,i,v,w in G:P[a]['B'][i]['v']=w;P[a]['B'][i]['e']=P[a]['B'][i]['e'][1:]
    shutil.copy(f,f[:-4]+'_p.pkl');pickle.dump(P,open(f,'wb'))
print('all',tot)
