# post offices whose point lies just outside their state, or in a wrong place -> out12/pin2.pkl
import pickle,collections,numpy as np,re,sys
Z=pickle.load(open('out12/pin.pkl','rb'));R=Z['R'];P=Z['P'];N=len(R);stc=[g['zz'] for g in Z['st_']]
S=np.array([r[5] for r in R]);inst=np.array([Z['st'][i]>=0 and stc[Z['st'][i]]==R[i][5] for i in range(N)])
km=np.c_[P[:,0]*111.3*np.cos(np.radians(P[:,1])),P[:,1]*110.9]
# points just outside the outline of their own state (coast, border): keep if a seat of the state is within 3 km -> handled later as unsure
D=collections.defaultdict(collections.Counter)
for i in range(N):
    if inst[i]:D[R[i][5],R[i][4]][Z['di'][i]]+=1
okd=np.zeros(N,bool)
for i in range(N):
    if inst[i]:
        c=D[R[i][5],R[i][4]];n=sum(c.values());okd[i]=c[Z['di'][i]]>=max(2,.04*n) or c[Z['di'][i]]==max(c.values())
print('in state',inst.sum(),'district fits',okd.sum())
by=collections.defaultdict(list)
for i in range(N):by[R[i][0]].append(i)
keep=np.zeros(N,bool);bad=0;none=[];spread=[]
for p,I in by.items():
    I=np.array(I);g=I[okd[I]]
    if not len(g):g=I[inst[I]]
    if not len(g):none.append(p);continue
    # the middle: most offices of a PIN stand close together
    m=np.median(km[g],0);d=np.hypot(*(km[g]-m).T);md=np.median(d)
    if len(g)>2:
        h=g[d<=max(12,4*md)];h=h if len(h) else g
    else:h=g
    keep[h]=1;bad+=len(I)-len(h);spread.append(np.hypot(*(km[h]-np.median(km[h],0)).T).max())
print('pins',len(by),'without a usable point',len(none),'offices left out',bad,'spread km pct',np.percentile(spread,[50,90,99,100]).round(1))
# a PIN far from the others with the same first four figures
pre=collections.defaultdict(list);C={}
for p,I in by.items():
    I=np.array(I);h=I[keep[I]]
    if len(h):C[p]=np.median(km[h],0);pre[p[:3]].append(p)
far=[]
for q,L in pre.items():
    if len(L)<4:continue
    M=np.median([C[p] for p in L],0);d={p:float(np.hypot(*(C[p]-M))) for p in L};md=np.median(list(d.values()))
    for p in L:
        if d[p]>max(60,5*md):far.append((p,round(d[p]),round(md),R[by[p][0]][1],R[by[p][0]][4]))
print('far from their neighbours',len(far),far[:25])
pickle.dump((keep,none,[f[0] for f in far],C),open('out12/pin2.pkl','wb'))
print(collections.Counter(p[:2] for p in none).most_common(20))
for p in ('110001','110096','400001','400053','560001','560034','700001','600001','600004','500001','500081','226001','462001','800001','302001','380001','411001','682001','781001','751001','641001','160017','744101','682555','194101','737101','403001','201301','122001','248001'):
    I=np.array(by.get(p,[]));h=I[keep[I]] if len(I) else []
    c=collections.Counter(Z['ac_'][Z['ac'][i]]['n'] if Z['ac'][i]>=0 else '-' for i in h);print(p,[R[i][1] for i in I][:3],len(I),len(h),c.most_common(4),Z['pc_'][Z['pc'][h[0]]]['n'] if len(h) and Z['pc'][h[0]]>=0 else '')
