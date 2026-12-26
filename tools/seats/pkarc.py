# arcs of a TopoJSON as one string: zigzag deltas, 1-4 characters each; an arc starts at the last point of the one before
import json,sys
AL=[chr(c) for c in range(33,127) if c not in(34,92,60)];N=91;S1=70;assert len(AL)==N
def num(v,o):
    v=v*2 if v>=0 else -v*2-1
    if v<S1:o.append(AL[v])
    elif v<S1+20*N:v-=S1;o.append(AL[S1+v//N]);o.append(AL[v%N])
    else:v-=S1+20*N;assert v<N**3,v;o.append(AL[90]);o.append(AL[v//(N*N)]);o.append(AL[v//N%N]);o.append(AL[v%N])
def pack(A):
    o=[];X=Y=0
    for a in A:
        num(len(a),o);x=y=0
        for i,(dx,dy) in enumerate(a):
            if i:num(dx,o);num(dy,o);x+=dx;y+=dy
            else:num(dx-X,o);num(dy-Y,o);x,y=dx,dy
        X,Y=x,y
    return ''.join(o)
def unpack(s):
    I={c:i for i,c in enumerate(AL)};p=0
    def g():
        nonlocal p
        v=I[s[p]];p+=1
        if v==90:v=S1+20*N+(I[s[p]]*N+I[s[p+1]])*N+I[s[p+2]];p+=3
        elif v>=S1:v=S1+(v-S1)*N+I[s[p]];p+=1
        return -(v+1)//2 if v&1 else v//2
    A=[];X=Y=0
    while p<len(s):
        n=g();a=[];x=y=0
        for i in range(n):
            dx,dy=g(),g()
            if not i:dx+=X;dy+=Y
            x+=dx;y+=dy;a.append([dx,dy])
        X,Y=x,y;A.append(a)
    return A
def load(f):
    t=json.load(open(f))
    if isinstance(t['arcs'],str):t['arcs']=unpack(t['arcs'])
    return t
if __name__=='__main__':
    a,b=sys.argv[1:3];t=json.load(open(a));A=t['arcs'];t['arcs']=pack(A);assert unpack(t['arcs'])==[[list(p) for p in x] for x in A];j=json.dumps(t,ensure_ascii=False,separators=(',',':'));open(b,'w').write(j);print(b[-24:],'arcs',len(A),'points',sum(map(len,A)),'arc bytes',len(json.dumps(A,separators=(',',':'))),'->',len(t['arcs']),'file',len(j.encode()))
