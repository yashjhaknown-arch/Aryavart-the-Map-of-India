# wideclose.py KEY…: the two (three) biggest candidates of a seat: could they stand the other way round without anyone having more booth votes than in the final result? What does the ballot order say?
import sys,pickle,itertools
S='work/b14/';sys.path.insert(0,S);KS=sys.argv[1:];sys.argv=['x'];import ballot as B
for k in KS:
    M=pickle.load(open(S+f'mt_{k}.pkl','rb'));st=k[:2] if k[:2]!='au' else 'ap';A=B.NAT|set(B.ST.get(st,'').split())|({'JSP','JnP'} if k=='ap24v' else set());key=B.keyer(st);o=[];n=0
    for a,d in sorted(M.items(),key=lambda t:str(t[0])):
        of,m,T=d['of'],d['map'],d['T'];c=sorted((x,q) for x,q in m.items() if q<len(of) and not of[q][0].startswith('Other cand'))
        if len(c)<2:continue
        z={q:(0 if of[q][1] in A else 2 if of[q][1]=='IND' else 1,key(of[q][0])) for _,q in c};bad=lambda s:sum((3 if z[x][0]!=z[y][0] else 2 if z[x][0]==0 else 1) for x,y in itertools.combinations(s,2) if z[x]>z[y])
        s=[q for _,q in c];tot=sum(x[2] for x in of);big=[i for i,q in enumerate(s) if of[q][2]>.02*tot]
        for i,j in itertools.combinations(big,2):
            p,q=s[i],s[j];tp,tq=T[c[i][0]],T[c[j][0]]
            if tq<=1.002*of[p][2]+3 and tp<=1.002*of[q][2]+3 and min(tq/of[p][2],tp/of[q][2])>min(tp/of[p][2],tq/of[q][2])-.05:
                w=s[:];w[i],w[j]=w[j],w[i];n+=1;b0,b1=bad(s),bad(w);o.append(('EXCHANGE?' if b1<b0 else 'ok' if b1>b0 else 'open',a,d.get('read'),(of[p][0][:16],of[p][1],of[p][2],int(tp),c[i][0]),(of[q][0][:16],of[q][1],of[q][2],int(tq),c[j][0]),b0,b1))
    print(k,'pairs that could be exchanged',n,{w:sum(1 for x in o if x[0]==w) for w in('ok','EXCHANGE?','open')},*[x for x in o if x[0]!='ok'],sep='\n   ')
