# compare the sum of the places of every district of 2011 with the growth stated for it
import pickle,collections as C
B='./'
S=pickle.load(open(B+'au/says.pkl','rb'));keep,G,out=pickle.load(open(B+'au/g3.pkl','rb'));good,G4=pickle.load(open(B+'au/g4.pkl','rb'))
H=pickle.load(open(B+'au/hist.pkl','rb'));inv={o[4]:d for d,o in out.items()};ST=pickle.load(open(B+'au/stated.pkl','rb'))
n=C.Counter();bad=[];GQ={};K2={}
for q,r in G4.iterrows():
    d=inv.get(q);a=list(S.get(q,[]))
    if d:a+=[float(x) for x in out[d][2]]
    t=out[d][0] if d else None
    s=r.g if r.c>=.93 else None
    ms=s is not None and any(abs(s-x)<=.6 for x in a);mt=t is not None and any(abs(t-x)<=.6 for x in a)
    n[('stated' if a else 'not stated','sum agrees' if ms else 'sum differs','table agrees' if mt else 'table differs or none')]+=1
    GQ[q]=ms
    if d and (ms or mt):K2[d]=t if mt else s
    if a and not ms:bad.append((r.s,d or q,round(r.g,2),round(r.c,2),a))
for k,v in n.most_common():print(v,k)
print('unchanged districts kept',len(K2),'of',len(out),'| 2011 districts whose places agree',sum(GQ.values()),'of',len(GQ))
print(bad[:40]);pickle.dump((K2,GQ),open(B+'au/g6.pkl','wb'))
