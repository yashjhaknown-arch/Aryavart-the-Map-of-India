# Do the columns of a sheet follow the ballot paper? Recognised parties first, then registered ones, then independents, each group by the first letter in the script of the state.
# In seats of which only a part of the booths is there, two candidates of like strength can be taken for each other: such a pair stands out here.   ballot.py KEY… [-a: every seat, not only those in part]
import pickle,re,sys,itertools
B='work/b14/'
NAT={'AITC','BJP','BSP','CPI','CPM','INC','NCP','CPI(M)','NPP','NPEP'}
ST=dict(wb='AIFB RSP',ap='TDP YSRCP TRS AIMIM YSRC',ts='TDP TRS YSRCP AIMIM YSRC BRS',au='TDP TRS YSRCP AIMIM YSRC LSP PRAP',br='RJD JD(U) LJP RLSP LJP(RV) LJPRV BLSP',up='SP RLD AD(S) ADS ADAL',uk='UKD UKKD SP',tn='DMK ADMK AIADMK PMK MDMK DMDK NTK VCK AMMK MNM',kl='IUML KEC(M) JD(S) RSP KEC KECM MUL',rj='NPEP LSP RLTP',pb='SAD AAAP AAP SAD(M) SADM SAD(A)',od='BJD JMM',gj='',mn='NPF NPEP PDA MSCP',mz='MNF ZPM MPC ZNP MZPC',sk='SDF SKM',hr='INLD HJC HJCBL HJC(BL) JNJP JJP',dl='AAAP AAP',ml='UDP HSPDP KHNAM NPEP PDF',mh='SHS MNS SS')
IND='a i u e o k kh g gh c ch j jh t th d dh n p ph b bh m y r l v sh s h'.split();GUR='u o a i e s sh h k kh g gh c ch j jh t th d dh n p ph b bh m y r l v'.split();TAM='a i u e o k g c s j t d n p b m y r l v h'.split();ENG='a b c d e f g h i j k l m n o p q r s t u v w x y z'.split()
def keyer(st):
    L=GUR if st=='pb' else TAM if st=='tn' else ENG if st in('ml','mz','nl','sk','mn','ar') else IND;O={c:i for i,c in enumerate(L)}
    if st=='wb':O['v']=O['bh'];O['y']=O['j']
    if L is TAM:
        for a,b in(('g','k'),('s','c'),('d','t'),('b','p')):O[a]=O[b]
    def key(s):
        s=re.sub('[^a-z. ]','',s.lower()).strip();w=[x for x in re.split('[. ]+',s) if x]
        while len(w)>1 and (w[0] in('dr','md','mst','sk','smt','adv','prof','advocate','colonel','professor','sri','shri','kumari','km','ku','er','mohd','mohammad') or len(w[0])==1):w=w[1:]
        s=w[0] if w else ''
        if L is not ENG:s=s.replace('z','j').replace('f','ph').replace('q','k').replace('w','v').replace('x','k')
        return O.get(s[:2],O.get(s[:1],0))
    return key
def look(k,every=False):
    st=k[:2];A=NAT|set(ST.get(st,'').split());key=keyer(st);M=pickle.load(open(B+f'mt_{k}.pkl','rb'));n=part=0;R=[]
    for g,d in sorted(M.items(),key=lambda t:str(t[0])):
        of,m,T=d['of'],d['map'],d['T'];t=sum(c[2] for c in of)
        if not m or not t:continue
        cov=float(sum(T)/t);n+=1
        if cov<.3 or (cov>.955 and not every):continue
        part+=1;c=sorted((a,b) for a,b in m.items() if b<len(of))
        z={b:(0 if of[b][1] in A else 2 if of[b][1]=='IND' else 1,key(of[b][0])) for _,b in c}
        def bad(seq):# pairs that stand the wrong way round, recognised parties count most
            return sum((3 if z[x][0]!=z[y][0] else 2 if z[x][0]==0 else 1) for x,y in itertools.combinations(seq,2) if z[x]>z[y])
        S=[b for _,b in c];big=[i for i,b in enumerate(S) if of[b][2]>.04*t];b0=bad(S);best=None
        for i,j in itertools.combinations(big,2):
            q=S[:];q[i],q[j]=q[j],q[i];b1=bad(q)
            if b1<b0 and (best is None or b1<best[0]):best=(b1,i,j)
        if best:
            _,i,j=best;R.append((g,round(cov,2),b0,best[0],d['read'],[(of[S[x]][0][:18],of[S[x]][1],int(T[c[x][0]]),round(T[c[x][0]]/max(1,of[S[x]][2])/cov,2),round(T[c[x][0]]/max(1,of[S[y]][2])/cov,2)) for x,y in((i,j),(j,i))]))
    return n,part,R
if __name__=='__main__':
    ev='-a' in sys.argv
    for k in [a for a in sys.argv[1:] if a!='-a']:
        try:n,p,R=look(k,ev)
        except Exception as e:print(k,'?',repr(e)[:80]);continue
        print('==',k,'seats',n,'in part',p,'to look at',len(R))
        for r in R:print('  ',*r)
