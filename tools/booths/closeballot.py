# closeballot.py: the close pairs of close.log in sheets matched by their sums: does the order on the ballot paper speak for the present columns or for the exchange?
import sys,re,pickle,os,itertools,ast
S='work/b14/';sys.path.insert(0,S);sys.argv=['x'];import ballot as B
D='work/n75/';k=None;R=[]
for l in open(D+'close.log'):
    if re.match(r'^[a-z]',l):k=l.strip();continue
    if not l.strip().startswith('('):continue
    t=ast.literal_eval(l.strip());kk=k[:2]+k[4:6]+('v' if k[-1]=='v' else '');kk={'ap09':'au09','ap14':'au14'}.get(kk,kk);f=S+f'mt_{kk}.pkl'
    if not os.path.exists(f):kk=kk.rstrip('v') if os.path.exists(S+f"mt_{kk.rstrip('v')}.pkl") else kk+'s';f=S+f'mt_{kk}.pkl'
    if not os.path.exists(f):R.append((k,t[0],'no sheet'));continue
    M=B.__dict__.setdefault('_c',{}).setdefault(kk,None) or pickle.load(open(f,'rb'));B._c[kk]=M;d=M.get(t[0])
    if not d or 'map' not in d or not d['map']:R.append((k,t[0],'no map'));continue
    of,m=d['of'],d['map'];st=k[:2];A=B.NAT|set(B.ST.get(st,'').split());key=B.keyer(st);c=sorted((a,b) for a,b in m.items() if b<len(of));z={b:(0 if of[b][1] in A else 2 if of[b][1]=='IND' else 1,key(of[b][0])) for _,b in c}
    bad=lambda q:sum((3 if z[x][0]!=z[y][0] else 2 if z[x][0]==0 else 1) for x,y in itertools.combinations(q,2) if z[x]>z[y])
    s=[b for _,b in c];norm=lambda n:re.sub('[^a-z]','',n.lower())[:9];I=[i for i,b in enumerate(s) if norm(of[b][0])==norm(t[2])];J=[i for i,b in enumerate(s) if norm(of[b][0])==norm(t[5])]
    if len(I)!=1 or len(J)!=1:R.append((k,t[0],'names'));continue
    q=s[:];q[I[0]],q[J[0]]=q[J[0]],q[I[0]];R.append((k,t[0],bad(s),bad(q),d.get('read'),t))
C={}
for r in R:
    w=r[2] if isinstance(r[2],str) else 'names read' if r[4] and r[4]>.8 else 'ballot agrees' if r[2]<r[3] else 'no help' if r[2]==r[3] else 'EXCHANGE?'
    C.setdefault(w,[]).append(r)
print({w:len(v) for w,v in C.items()})
for w in('EXCHANGE?','no help'):
    for r in C.get(w,[]):
        t=r[5];print(w,r[0],r[1],r[2:4],r[4],t[1],t[2],t[3],t[4],'|',t[5],t[6],t[7],'gain',t[8])
