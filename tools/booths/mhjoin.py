# the Maharashtra 2024 assembly sheets, typed and scanned, under their seat numbers → b14/par_mh24v.pkl
import json,pickle,sys
S='work/';L=json.load(open(S+'n75/mh_list.json'));I={int(k):v for k,v in json.load(open(S+'n75/mhid.json')).items()}
T=pickle.load(open(S+'b14/par_mh24qt.pkl','rb'));Q=pickle.load(open(S+'b14/par_mh24q.pkl','rb'));P={};W={}
TY={30:55,32:58,55:35,59:196,71:207,77:213,83:190,84:191,91:83,93:84,94:85,95:86,96:87,97:89,98:88,99:90,100:91,103:102}
LS=set(range(1,8))|{9,10,12,13,14,15,16,17,18,19,20,21,23}|set(range(34,49))
for i,a in TY.items():
    if T.get(i):P[a]=T[i];W[a]=i
print('typed',len(P))
for i,d in Q.items():
    if i in LS or len(d['B'])<8:continue
    g=L[i-1][1];f=I[i];a=g
    if a is None:
        c=[x for x in f if x[0]<.02 and .8<x[2]<1.03 and (L[i-1][2]!='chanda.nic.in' or 70<=x[1]<=75)]
        a=c[0][1] if c else None
    if a is None:print('no seat',i,L[i-1][2:4],len(d['B']),f);continue
    if a in P and len(P[a]['B'])>=len(d['B']):continue
    P[a]=d;W[a]=i
print('seats',len(P),'booths',sum(len(d['B']) for d in P.values()));json.dump(W,open(S+'n75/mh_where.json','w'));pickle.dump(P,open(S+'b14/par_mh24v.pkl','wb'),4)
