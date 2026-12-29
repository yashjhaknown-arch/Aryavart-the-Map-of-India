# seats known only in part in which two bigger candidates could change places without any sum rising above the official one: does the ballot order settle it?
import pickle,sys,ballot
B=ballot.B
for k in sys.argv[1:]:
    st=k[:2];A=ballot.NAT|set(ballot.ST.get(st,'').split());key=ballot.keyer(st);M=pickle.load(open(B+f'mt_{k}.pkl','rb'));N={}
    import glob
    for f in glob.glob(B+f'nm_{k}_[0-9]*.pkl'):N.update(pickle.load(open(f,'rb')))
    ok=[];un=[]
    for g,d in sorted(M.items(),key=lambda t:str(t[0])):
        of,m,T=d['of'],d['map'],d['T'];t=sum(c[2] for c in of)
        if not m or not t:continue
        r=float(sum(T)/t)
        if not .345<=r<=1.02:continue
        q=[(a,b) for a,b in m.items() if b<len(of) and of[b][2]>.05*t]
        for i in range(len(q)):
            for j in range(i):
                (a,x),(b,y)=sorted((q[i],q[j]))
                if T[a]>of[y][2]*1.003 or T[b]>of[x][2]*1.003:continue
                f=lambda c,o:abs(T[c]/of[o][2]/r-1)
                now=max(f(a,x),f(b,y));sw=max(f(a,y),f(b,x))
                # the votes that would be missing: nobody's share of the missing part may be absurd
                if sw>now+(.22 if r<.975 else .02+(1-min(r,1))):continue
                if abs(T[a]-of[x][2])<=3 and abs(T[b]-of[y][2])<=3:continue
                if (d['read'] or 0)>=.75:ok.append(g);continue
                n=N.get(g) or {};L=lambda c,o:n[c][1][o] if c in n and n[c][1] else 0
                if (L(a,x)>=70 and L(a,x)>L(a,y)+8) or (L(b,y)>=70 and L(b,y)>L(b,x)+8):ok.append(g);continue
                z=lambda o:(0 if of[o][1] in A else 2 if of[o][1]=='IND' else 1,key(of[o][0]))
                (ok if z(x)<z(y) else un).append((g,round(r,2),(a,of[x][0][:20],of[x][1],int(T[a])),(b,of[y][0][:20],of[y][1],int(T[b])),'same letter' if z(x)==z(y) else 'against the order'))
    print('==',k,'settled',len(ok),'undecided',len(un))
    for u in un:print('  ',*u)
