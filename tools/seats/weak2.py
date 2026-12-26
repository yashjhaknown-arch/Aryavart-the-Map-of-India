# places without stations of their own that left their old seat: back again when the voters of both seats say so -> out12/put.pkl {(state, place code): seat}
import pickle,pandas as pd,numpy as np,collections,shapely,os,sys
B='./';sys.path.insert(0,B);import relab
c=pickle.load(open(B+'out12/pt13.pkl','rb'));o=pickle.load(open(B+'out12/pt_n.pkl','rb'));C=pd.read_pickle(B+'out/cen.pkl');K=C.kp.fillna(0).to_dict();R,ex,ST=pickle.load(open(B+'out12/p13.pkl','rb'));A=pickle.load(open(B+'out12/allow.pkl','rb'));S=collections.Counter({i:r[0] for i,r in R.items()});put={};LOG=[]
for st in A:
    D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));r=pickle.load(open(B+f'out12/rd/{st}_r.pkl','rb'));U=D['u'];ids=r['ids'];code,al=A[st];N=len(U);m=len(ids);sp=r['split'];sw=D['s'].w.values;k=(r['un']>=0)&(sw>0);n=np.zeros((N,m),np.float32);np.add.at(n,(r['un'][k],r['j'][k]),1);tv=U.tv.values;cnt=collections.Counter(tv);x=U.x.values*np.cos(np.radians(U.y.mean()))*111.3;y=U.y.values*111.3
    from scipy.spatial import cKDTree
    T=cKDTree(np.column_stack((x,y)));sq={i:q for q,i in enumerate(ids)};L=r['L'];cand=[]
    for u in range(N):
        q=tv[u];p=K.get(q,0)
        if sp[u] or cnt[q]>1 or p<300 or q in relab.PUT or q in relab.KEEP:continue
        a=c.get(q);b=o.get(q)
        if not a or not b:continue
        a=max(a,key=lambda t:t[1])[0];b=max(b,key=lambda t:t[1]);
        if a==b[0] or b[1]<.8 or b[0] not in sq or code[u] not in al.get(b[0],()) or a not in ex or b[0] not in ex:continue
        if n[u,sq[a]]-n[u,sq[b[0]]]>(2 if p>4000 else 1 if p>1600 else 0) or (n[u].sum()>=max(1,.35*p/1100) and n[u,sq[a]]>=n[u,sq[b[0]]]):continue
        cand.append((p,u,q,a,b[0]))
    cand.sort(reverse=True);done=0;ppl=0
    lab=L.copy()
    for rd in range(3):
        ch=0
        for p,u,q,a,b in cand:
            if (st,q) in put:continue
            g=abs(np.log(S[a]/ex[a]))+abs(np.log(S[b]/ex[b]))-abs(np.log(max(S[a]-p,1)/ex[a]))-abs(np.log((S[b]+p)/ex[b]))
            if g<.25*p/ex[b] or g<=0:continue
            nb=[v for v in T.query_ball_point((x[u],y[u]),max(2.5,1.6*np.sqrt(U.g.values[u].area*11600))) if v!=u]
            if not any(lab[v]==sq[b] for v in nb):continue # not next to its old seat any more
            put[st,q]=b;S[a]-=p;S[b]+=p;lab[u]=sq[b];done+=1;ppl+=p;ch+=1;LOG.append((p,q,U.tv_name.values[u],a,b,round(g,3)))
        if not ch:break
    print(st,'candidates',len(cand),'moved back',done,'people',int(ppl))
print('all',len(put),sum(l[0] for l in LOG));pickle.dump(put,open(B+'out12/put.pkl','wb'))
f=lambda S:(lambda r:(round(float(np.median(np.abs(np.log(r)))),4),round(float((np.abs(np.log(r))<np.log(1.1)).mean()),3),round(float((np.abs(np.log(r))<np.log(1.25)).mean()),3)))(np.array([S[i]/ex[i] for i in ex if i.split('-')[0] in A and S[i]>0]))
print('fit before',f({i:r[0] for i,r in R.items()}),'after',f(S));LOG.sort(reverse=True);print(LOG[:25])
