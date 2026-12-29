# sheets without row lines whose columns are printed a little higher or lower than their neighbours: the n-th number of every column belongs to the n-th row
import sys;sys.path.insert(0,'work/ocr')
import pymupdf,grid,net,cv2,numpy as np,pickle,collections
B='work/b14/'
def words(im):
    b=grid.ink(im);H,W=b.shape
    for k in((1,120),(90,1)):b=cv2.subtract(b,cv2.dilate(cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones(k,np.uint8)),np.ones((3,3),np.uint8)))
    n,_,s,_=cv2.connectedComponentsWithStats(b,connectivity=8);C=[tuple(int(v) for v in s[i][:4]) for i in range(1,n) if 11<=s[i][3]<=32 and 2<=s[i][2]<=30 and s[i][4]>=18]
    C.sort();w=[]
    for x,y,a,h in C:
        for q in w[::-1]:
            if x-q[2]<11 and x>=q[0] and min(y+h,q[3])-max(y,q[1])>.5*min(h,q[3]-q[1]):q[2]=max(q[2],x+a);q[1]=min(q[1],y);q[3]=max(q[3],y+h);break
        else:w.append([x,y,x+a,y+h])
    return w
def sheet(im,k):
    im=grid.straight(im);w=words(im);X=np.array([(q[0]+q[2])/2 for q in w]);o=np.argsort(X);G=[[o[0]]]
    for a,b in zip(o,o[1:]):
        if X[b]-X[a]>9:G.append([])
        G[-1].append(b)
    G=[g for g in G if len(g)>=6]
    return im,w,G
def rows(im,n0=26):
    im,w,_=sheet(im,0);X=np.array([(q[0]+q[2])/2 for q in w]);Y=np.array([(q[1]+q[3])/2 for q in w]);H=np.histogram(X,bins=np.arange(0,im.shape[1]+8,8))[0];H=np.convolve(H,[1,1,1,1,1],'same');C=[]
    # columns: heaps of words one above the other
    for i in np.argsort(-H):
        x=i*8+4
        if H[i]<5:break
        if all(abs(x-c)>38 for c in C):C.append(x)
    C=sorted(C);C=[float(np.median(X[abs(X-c)<30])) for c in C];M=[np.where(abs(X-c)<30)[0] for c in C]
    M=[m[np.argsort(Y[m])] for m in M];return im,w,X,Y,C,M
def fit(Y,M,C,n):# the evenly spaced run of n numbers in every column
    O=[]
    for m in M:
        y=Y[m];best=None
        for i in range(len(y)-n+1):
            t=y[i:i+n];g=np.diff(t);r=g.std()/g.mean() if n>2 else 0
            if r<.12 and (best is None or i>=0):best=(i,t[0],(t[-1]-t[0])/(n-1),r)
        O.append(best)
    return O
def grid_(Y,M,X,want=26):# first row, distance of the rows, middle of every column
    q=collections.Counter(len(m) for m in M if len(m)>4)
    for n,_ in q.most_common(4):
        O=[o for o in fit(Y,M,None,n) if o];
        if len(O)<4:continue
        s=float(np.median([o[2] for o in O]));y=float(np.median([o[1] for o in O]));O=[o for o in O if abs(o[1]-y)<8 and abs(o[2]-s)<.6]
        if len(O)>=4:return y,s,n
GOOD=[]
def one(im,cols):
    im,w,X,Y,C,M=rows(im);k=[j for j,c in enumerate(C) if c>.045*im.shape[1]];C=[C[j] for j in k]
    if len(C)!=cols and GOOD:
        G=np.median(np.array([c for c,_ in GOOD]),0);b=max(range(-130,131,3),key=lambda t:(np.abs(X[:,None]-G[None]-t).min(1)<16).sum());C=[float(c+b) for c in G]
    if len(C)!=cols:return len(C)
    M=[np.where(abs(X-c)<30)[0] for c in C];M=[m[np.argsort(Y[m])] for m in M];g=grid_(Y,M,X)
    if not g and GOOD:# few rows only: the spacing of the other pages, the place where most numbers fit
        s=float(np.median([s for _,s in GOOD]));m=np.concatenate(M);t=Y[m]/s;a=np.angle(np.exp(2j*np.pi*t).sum())/2/np.pi;q=np.round(t-a);z=[v for v,c in collections.Counter(q[abs(t-a-q)<.16]).items() if c>=.5*cols]
        if z:g=((min(z)+a)*s,s,int(max(z)-min(z)+1))
    if not g:return len(C)
    y,s,n=g
    if len(C)!=cols:return len(C)
    b=grid.ink(im);L=cv2.dilate(cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((70,1),np.uint8))|cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((1,120),np.uint8)),np.ones((3,5),np.uint8));im=im.copy();im[L>0]=cv2.medianBlur(im,31)[L>0]# the frame lines painted over
    e=[(a+b)/2 for a,b in zip(C,C[1:])];x0=[max(0,2*C[0]-e[0])]+e;x1=e+[min(im.shape[1],2*C[-1]-e[-1])];I=[];K=[]
    for j in range(cols):
        t=(Y[M[j]]-y)/s;a=np.angle(np.exp(2j*np.pi*t).sum())/2/np.pi;q=np.round(t-a);u=q[abs(t-a-q)<.2];l=max(u) if len(u) else n-1;o=a+(l-(n-1) if abs(l-(n-1))<=1 else 0)# how far this column sits from the first ones; its last number belongs to the last row
        for i in range(n):
            c=grid.cut(im,(int(x0[j])+3,int(y+(i+o)*s-s*.5)+1,int(x1[j])-3,int(y+(i+o)*s+s*.5)))
            if c is not None:I.append(c);K.append((i,j))
    T=net.read2(I,True);o=[[('',0,[]) for _ in range(cols)] for _ in range(n)]
    for (i,j),t in zip(K,T):o[i][j]=t
    R=[(y+i*s,r) for i,r in enumerate(o)]
    if sum(adds(r) for _,r in R)>.5*len(R):GOOD.append((C,s))
    return R
def adds(r):z=[V(t) or 0 for t in r];return sum(z[1:21])>0 and sum(z[1:21]) in(z[22],z[24])
def read(f,cols=26,clean=0):
    d=pymupdf.open(f);R=[];mis=[];GOOD.clear();N=len(d)
    for p in sorted(range(N),key=lambda p:abs(p-N//2)):# the middle pages first, they are full
        im=grid.page(d[p]);b=None
        if clean:# a grainy copy: only heaps of dark points as large as a digit stay
            g=cv2.GaussianBlur(im,(0,0),.9);k,lab,st,_=cv2.connectedComponentsWithStats((g<150).astype(np.uint8),connectivity=8);ok=np.zeros(k,bool);ok[1:]=(st[1:,4]>=22)&(st[1:,3]>=9);im=np.where(ok[lab],g,250).astype(np.uint8)
        for t in(0,1):
            x=one(im if not t else cv2.rotate(im,cv2.ROTATE_180),cols)
            if isinstance(x,int):b=b or (-1,x);continue
            g=sum(adds(r) for _,r in x)
            if b is None or g>b[0]:b=(g,x)
            if g>.4*len(x):break
        if b[0]<0:mis.append((p,b[1]))
        else:R+=[(p,y,r) for y,r in b[1]]
    return sorted(R,key=lambda r:r[:2]),mis
V=lambda t:int(t[0]) if t[0].isdigit() and len(t[0])<7 else None
if __name__=='__main__':
    R,mis=read(B+f'f/{sys.argv[1]}/{sys.argv[2]}.pdf',clean=int(sys.argv[3]) if len(sys.argv)>3 else 0);print('pages not read',mis,'rows',len(R));ok=0
    for p,y,r in R:
        v=[V(t) for t in r];z=[0 if x is None else x for x in v];good=sum(z[1:21])==z[22] or sum(z[1:21])==z[24];ok+=good
        if not good:print(p,int(y),' '.join(t[0] or '.' for t in r),'|',sum(z[1:21]))
    print('rows that add up',ok)
