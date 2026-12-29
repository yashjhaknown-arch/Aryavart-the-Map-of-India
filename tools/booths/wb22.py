# Lok Sabha 2014, West Bengal: seat 23 (one table for all seven segments, every row with a running number and the number of the booth) and segment 137 of seat 22 (digits written apart)
import sys,pickle,copy,re;sys.path.insert(0,'work/b14')
import halves,pymupdf
B=halves.B+'b14/';Q=pickle.load(open(B+'pair_wb14s.pkl','rb'));P=pickle.load(open(B+'par_wb14s.pkl','rb'));T=P[140]['B'][0]
GAP=float(sys.argv[1]) if len(sys.argv)>1 else 1.2
def rows(p):# words of a line, with digits that stand close together joined
    w=sorted([tuple(pymupdf.Rect(t[:4])*p.rotation_matrix)+(t[4],) for t in p.get_text('words')],key=lambda t:(t[1]+t[3])/2);R=[]
    for t in w:
        y=(t[1]+t[3])/2
        if R and abs(y-R[-1][0])<3.5:R[-1][1].append(t)
        else:R.append([y,[t]])
    for y,r in R:
        r.sort(key=lambda t:t[0]);o=[]
        for t in r:
            if o and t[0]-o[-1][1]<GAP and len(t[4])==1:o[-1]=(o[-1][0],t[2],o[-1][2]+t[4])
            else:o.append((t[0],t[2],t[4]))
        yield y,[x[2] for x in o]
def row(p,y,ps,v,t,e):r=copy.deepcopy(T);r.update(p=p,y=y,h=[ps],v=v,t=t,e=e,ps=ps);r.pop('seq',None);return r
def put(n,O,k,pages):
    s=[r['ps'] for r in O];Q[n]=dict(B=O,T=[],bad=[],k=k,SH=[(k+6,1,k+1,k+1)],pages=pages);print(n,'booths',len(O),'numbers',min(s),max(s),'twice',len(s)-len(set(s)),'missing',[x for x in range(1,max(s)) if x not in s][:8],'votes',sum(r['t'] for r in O))
d=pymupdf.open(B+'f/wb14m/23.pdf');S=[149,153,154,158,159,160,161];G={};off=None;i=-1;bad=0
for p in range(len(d)):
    for y,r in halves.lines(d[p]):
        z=[int(x) for x in r if x.isdigit()]
        if len(z)!=22:continue
        sl,ps,v,t=z[0],z[1],z[2:17],z[17]
        if sum(v)!=t:bad+=1;print('   not proven',p,z);continue
        if sl-ps!=off:off=sl-ps;i+=1
        G.setdefault(i,[]).append(row(p,y,ps,v,t,z[18:]))
print('segments found',{i:(g[0]['ps'],g[-1]['ps'],len(g)) for i,g in G.items()},'bad',bad)
if len(G)==7:
    for i,n in enumerate(S):put(n,G[i],15,len({r['p'] for r in G[i]}))
d=pymupdf.open(B+'f/wb14m/22.pdf');O=[]
for p in range(9):
    n=0
    for y,r in rows(d[p]):
        z=[int(x) for x in r if x.isdigit()]
        if len(z)>=17:
            v=z[1:14]
            if sum(v) in z[14:17]:O.append(row(p,y,z[0],v,sum(v),z[15:]));n+=1
            elif p in(1,2):print('   ?',p,r)
    if p<2:print(p,n,[r for y,r in rows(d[p])][12:14])
if O:put(137,O,13,9)
pickle.dump(Q,open(B+'pair_wb14s.pkl','wb'),4)
# segment 143 of seat 21, written the same way
d=pymupdf.open(B+'f/wb14m/21.pdf');O=[];Q=pickle.load(open(B+'pair_wb14s.pkl','rb'))
for p in range(10):
    for y,r in rows(d[p]):
        z=[int(x) for x in r if x.isdigit()]
        if len(z)>=19:
            v=z[1:17]
            if sum(v) in z[17:20]:O.append(row(p,y,z[0],v,sum(v),z[18:]))
            elif len(O)<3 or p==5:print('   ?',p,len(z),z)
if O:put(143,O,16,10)
print([''.join(r)[:90] for y,r in rows(d[0])][:9])
pickle.dump(Q,open(B+'pair_wb14s.pkl','wb'),4)
