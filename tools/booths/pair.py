# typed sheets whose rows stand on two lines, or run over two pages side by side → pair_KEY.pkl, which mt.py takes in place of its own reading: pair.py KEY n,n
import sys,pickle,collections,re
sys.path[:0]=['work/ocr/lib','work/ocr']
import pymupdf,numpy as np
pymupdf.TOOLS.mupdf_display_errors(False);B='work/b14/'
num=lambda s:re.fullmatch(r'\d{1,6}',s.replace(',',''))
def rows(p,gap):# lines of a page, close lines joined; only the numbers right of the name
    W=[w for w in p.get_text('words')];R=[]
    for w in sorted(W,key=lambda w:(w[1]+w[3])/2):
        y=(w[1]+w[3])/2
        if R and y-R[-1][0]<gap:R[-1][1].append(w)
        else:R.append([y,[w]])
    o=[]
    for y,r in R:
        r=sorted(r);lt=[w for w in r[:3] if re.fullmatch(r'\d{1,3}\s*\(?[A-Za-z]{1,2}\)?',w[4])];n=[(w[0],w[4].replace(',','') if num(w[4]) else re.match(r'\d+',w[4])[0]) for w in r if num(w[4]) or w in lt];x=[w for w in r if not num(w[4]) and w not in lt]
        if len(n)<4:continue
        hd=[w[4] for w in r[:3]];o.append((y,hd,n,' '.join(w[4] for w in x)))
    return o
def lay(T):
    c=collections.Counter()
    for r in T:
        v=[int(t) for _,t in r]
        for a in(0,1,2,3):
            z=0
            for j in range(a,len(v)):
                if j-a>=4 and v[j]==z and z>=20:c[(len(v),a,j)]+=1
                z+=v[j]
    return c
def read(f,al=False):# al: typed rows whose printed total is wrong are taken too; the seat's official result must then be met (mt.py shows it)
    D=pymupdf.open(f);best=None
    for gap in(3,6,9,12):
        P=[rows(p,gap) for p in D]
        for how in('one','next','half'):
            if how=='one':S=[(i,r) for i,q in enumerate(P) for r in q]
            else:
                h=len(P)//2;pr=[(i,i+1) for i in range(0,len(P)-1,2)] if how=='next' else [(i,i+h) for i in range(h)] if len(P)%2==0 else [];S=[]
                for a,b in pr:
                    ka,kb=[collections.Counter(len(r[2]) for r in P[x]).most_common(1) for x in(a,b)]
                    if not ka or not kb:continue
                    A=[r for r in P[a] if len(r[2])==ka[0][0]];C=[r for r in P[b] if len(r[2])==kb[0][0]]
                    m={}
                    for r in C:m[min(range(len(A)),key=lambda i:abs(A[i][0]-r[0]))]=r
                    for i,r in enumerate(A):
                        if i in m and abs(m[i][0]-r[0])<14:S.append((a,(r[0],r[1],r[2]+m[i][2],r[3])))
            c=lay([r[2] for _,r in S])
            if c:
                m=max(c.values());l=max([k for k,v in c.items() if v>=.9*m],key=lambda k:(k[2]-k[1],-k[1]))
                if best is None or m>best[0]:best=(m,l,how,gap,S)
    if not best:return None
    m,(n,a,j),how,gap,S=best;O=[];bad=[]
    XC=np.median(np.array([[x for x,_ in r[2]] for _,r in S if len(r[2])==n]),0)
    for p,(y,hd,q,tx) in S:
        v=[int(t) for _,t in q]
        if len(v)!=n:# numbers inside the name: every column takes the number that stands under it
            i=[min(range(len(q)),key=lambda i:abs(q[i][0]-x)) for x in XC]
            if len(q)<n-a-1 or any(abs(q[i[c]][0]-XC[c])>16 for c in range(a,j+1)):continue
            v=[int(q[i[c]][1]) for c in range(n)]
        if sum(v[a:j])==v[j] and v[j]>0:
            if v[j]>2600:continue
            O.append(dict(p=p,y=y,h=hd,v=v[a:j],t=v[j],e=v[j+1:],fix=0,lab=tx,x0=0,seq=len(O)+len(bad),ps=None,hc=[1,1,1]))
        elif al and 20<sum(v[a:j])<2000 and 0<v[j]<sum(v[a:j]) and sum(v[a:j])-v[j]<.2*v[j]:O.append(dict(p=p,y=y,h=hd,v=v[a:j],t=sum(v[a:j]),e=v[j+1:],fix=1,lab=tx,x0=0,seq=len(O)+len(bad),ps=None,hc=[1,1,1]))
        else:bad.append((p,y,hd,v,len(O)+len(bad)))
    seen=set();o=[]
    for b in O:# the number stands right before the votes; a row printed twice counts once
        d=[t for t in b['h'] if re.fullmatch(r'\d{1,3}\s*\(?[A-Za-z]{0,2}\)?',t)];t=d[1 if a>2 else a-1] if a and len(d)>=min(a,2) else None;b['ps']=int(t) if t and t.isdigit() else re.sub(r'[()\s]','',t).upper() if t else None
        k=(tuple(b['v']),str(b['ps']))
        if b['t']>60 and k in seen:continue
        seen.add(k);o.append(b)
    O=o
    return dict(B=O,T=[],bad=bad,k=j-a,SH=[(how,n,a,j,None)],pages=len(set(p for p,_ in S)),un=0,how=(how,gap,m))
if __name__=='__main__':
    import os
    K=sys.argv[1];q=B+f'pair_{K}.pkl';P=pickle.load(open(q,'rb')) if os.path.exists(q) else {}
    for n in map(int,sys.argv[2].split(',')):
        d=read(B+f'f/{K}/{n}.pdf','-all' in sys.argv);print(n,'was',len((P.get(n) or {}).get('B',[])),'now',None if not d else (len(d['B']),'bad',len(d['bad']),d['SH'],d['how'],[(b['ps'],b['v'][:4],b['t']) for b in d['B'][:2]]))
        if d and len(d['B'])>20:P[n]=d
    if '-n' not in sys.argv:pickle.dump(P,open(q,'wb'),4)
