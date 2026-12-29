# a scanned result sheet → its table: rows of cell pictures, found by the printed lines
import sys;sys.path.insert(0,'work/ocr/lib')
import cv2,numpy as np,pymupdf
cv2.setNumThreads(1);W=2200
def page(p):# the picture of a page in grey, about W wide when it lies flat
    I=p.get_images(full=True);im=None
    if len(I)==1 and not I[0][1] and not p.rotation:# the picture itself, as scanned
        try:
            x=pymupdf.Pixmap(p.parent,I[0][0])
            if x.n>1 or x.colorspace is None or x.colorspace.n>1:x=pymupdf.Pixmap(pymupdf.csGRAY,x)
            r=p.get_image_rects(I[0][0])
            if r and r[0].width*r[0].height>.5*p.rect.width*p.rect.height and abs(r[0].width/r[0].height-x.w/x.h)<.12*x.w/x.h:im=np.frombuffer(x.samples,np.uint8).reshape(x.h,x.stride)[:,:x.w*x.n:x.n].copy()
        except Exception:im=None
    if im is None:
        z=W/max(p.rect.width,p.rect.height);x=p.get_pixmap(matrix=pymupdf.Matrix(z,z),colorspace=pymupdf.csGRAY,alpha=False);im=np.frombuffer(x.samples,np.uint8).reshape(x.h,x.stride)[:,:x.w].copy()
    s=W/max(im.shape)
    return cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC) if abs(s-1)>.03 else im
def ink(im):
    g=cv2.GaussianBlur(im,(3,3),0);b=cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY_INV,41,14);return b
def straight(im):# the angle of the long printed lines
    q=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);b=ink(q);h=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((1,21),np.uint8));k,lab,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(h,np.ones((1,9),np.uint8)),connectivity=8);A=[]
    for i in range(1,k):
        x,y,w,hh,ar=st[i]
        if w<q.shape[1]//8 or hh>.25*w+6:continue
        s=lab[y:y+hh,x:x+w]==i;c=s.sum(0);j=np.where(c>0)[0]
        if len(j)<40:continue
        m=(s*np.arange(hh)[:,None]).sum(0)[j]/c[j];n=max(6,len(j)//8);d=float(np.median(j[-n:])-np.median(j[:n]))
        if d>30:A.append((np.degrees(np.arctan2(np.median(m[-n:])-np.median(m[:n]),d)),w))
    A=[t for t in A if abs(t[0])<12]
    if len(A)<4:return im
    A.sort();c=np.cumsum([w for _,w in A]);m=A[int(np.searchsorted(c,c[-1]/2))][0]
    if abs(m)<.12:return im
    M=cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),m,1);return cv2.warpAffine(im,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_LINEAR,borderValue=255)
def table(im,n=55):# → rows of boxes (x0,y0,x1,y1), and the mask of the lines
    r=_table(im,n)
    if len(r[0])<4:# upright lines that are broken between the rows
        for g in(13,21):
            q=_table(im,n,g)
            if len(q[0])>max(6,len(r[0])):return q
    return r
GAP=0
def _table(im,n=55,gap=0):
    gap=gap or GAP
    b=ink(im);H=cv2.morphologyEx(cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((1,7),np.uint8)),cv2.MORPH_OPEN,np.ones((1,n),np.uint8))
    P=[]# how far apart the rows are, measured in strips of the page
    for x in range(0,im.shape[1]-160,160):
        q=(H[:,x:x+160]>0).mean(1)>.6;e=np.where(q[1:]&~q[:-1])[0]
        if len(e)>5:P+=np.diff(e).tolist()
    P=[p for p in P if 14<p<140];pi=float(np.median(P)) if len(P)>20 else 45.
    if gap<0:# short pieces of upright lines, joined when they stand one above the other
        V=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((int(max(24,.75*pi)),1),np.uint8));k,lab,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(V,np.ones((1,3),np.uint8)),connectivity=8);S=[]
        for q in range(1,k):
            x,y,w,h,a=st[q]
            if w>26:continue
            yy,xx=np.where(lab[y:y+min(h,8),x:x+w]==q);t=x+float(np.median(xx));yy,xx=np.where(lab[y+max(0,h-8):y+h,x:x+w]==q);S.append((y,y+h,t,x+float(np.median(xx))))
        S.sort();V=V.copy()
        for n,(y0,y1,t0,t1) in enumerate(S):
            c=[(u[0],u) for u in S[n+1:] if -4<=u[0]-y1<=-gap*pi and abs(u[2]-t1)<=5+.03*max(0,u[0]-y1)]
            if c:u=min(c)[1];cv2.line(V,(int(t1),int(y1)-1),(int(u[2]),int(u[0])+1),255,2)
        V=cv2.morphologyEx(V,cv2.MORPH_OPEN,np.ones((int(max(38,2.2*pi)),1),np.uint8))
    else:V=cv2.morphologyEx(cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((gap,1),np.uint8)) if gap else b,cv2.MORPH_OPEN,np.ones((int(max(38,2.2*pi)),1),np.uint8))
    H=cv2.dilate(H,np.ones((1,15),np.uint8));V=cv2.dilate(V,np.ones((int(max(15,1.1*pi)),1),np.uint8));m=cv2.dilate(H|V,np.ones((3,3),np.uint8))
    k,lab,st,ce=cv2.connectedComponentsWithStats((m==0).astype(np.uint8),connectivity=4)
    C=[(x,y,x+w,y+h) for x,y,w,h,a in st[1:] if 13<=h<=120 and 13<=w<=520 and a>.72*w*h]
    if len(C)<12:return [],m
    C.sort(key=lambda c:c[0]);A=np.array(C,float);used=[False]*len(C);nx=[-1]*len(C);pv=[-1]*len(C)
    for i,(x0,y0,x1,y1) in enumerate(C):# the neighbour on the right
        j=np.where((A[:,0]>x1-2)&(A[:,0]<x1+16)&(np.minimum(A[:,3],y1)-np.maximum(A[:,1],y0)>.6*np.maximum(A[:,3]-A[:,1],y1-y0)))[0]
        if len(j):nx[i]=int(j[0]);pv[int(j[0])]=i
    R=[]
    for i in range(len(C)):
        if pv[i]<0:
            r=[i];g=set(r)
            while nx[r[-1]]>=0 and nx[r[-1]] not in g:r.append(nx[r[-1]]);g.add(r[-1])
            if len(r)>=5:R.append([C[q] for q in r])
    R.sort(key=lambda r:np.mean([c[1] for c in r]));return R,m
def loose(im):# a sheet without lines between its rows: the printed numbers themselves give the rows and the columns
    b=ink(im);l=cv2.dilate(cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((1,60),np.uint8))|cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((60,1),np.uint8)),np.ones((3,3),np.uint8));b[l>0]=0
    k,lab,st,ce=cv2.connectedComponentsWithStats(b,connectivity=8);C=[(x,y,w,h) for x,y,w,h,a in st[1:] if 9<=h<=46 and 2<=w<=150 and a>8 and h>.16*w]
    if len(C)<60:return []
    mh=float(np.median([c[3] for c in C]));C=[c for c in C if .7*mh<c[3]<1.45*mh];C.sort(key=lambda c:c[1]+c[3]/2);R=[]
    for c in C:
        y=c[1]+c[3]/2
        if R and y-R[-1][0]<.55*mh:R[-1][1].append(c);R[-1][0]+=(y-R[-1][0])/len(R[-1][1])
        else:R.append([y,[c]])
    o=[]
    for y,q in R:
        q.sort();w=[]
        for x,y0,ww,h in q:
            if w and x-w[-1][2]<.55*mh:w[-1][2]=max(w[-1][2],x+ww);w[-1][1]=min(w[-1][1],y0);w[-1][3]=max(w[-1][3],y0+h)
            else:w.append([x,y0,x+ww,y0+h])
        if len(w)>=6:o.append([(max(0,x0-4),max(0,y0-4),x1+4,y1+4) for x0,y0,x1,y1 in w])
    return o
import os
WIDE=int(os.environ.get('GRID_WIDE','0'))
def unline(im,c,w):# digits that run into the line on their right: the line is taken out, their strokes stay
    x0,y0,x1,y1=c;q=im[y0:y1,x0:min(im.shape[1],x1+w)].copy()
    if q.size<60 or q.shape[1]<8:return q
    hi=float(np.percentile(q[:,:max(4,x1-x0)],88));lo=float(q.min());b=q<hi-.45*(hi-lo);n=x1-x0;m=b.mean(0);L=[j for j in range(max(1,n-6),q.shape[1]) if m[j]>.74]
    if not L:return q[:,:n]
    l0=L[0];l1=l0
    while l1 in L:l1+=1
    e=l0
    while e>max(2,l0-3) and m[e-1]>.42:e-=1# the soft edge of the line
    k=b[:,max(0,e-1)]&b[:,max(0,e-2)];G=np.flatnonzero(np.diff(np.r_[0,k.astype(np.int8),0]))
    for a,z in zip(G[::2],G[1::2]):
        if z-a>12:k[a:z]=False# not a stroke that crosses
    q[:,e:]=hi
    for j in range(e,min(q.shape[1],e+3)):q[k,j]=lo
    return q[:,:min(q.shape[1],e+4)]
def cut(im,c,ho=30):# one cell → its digits on white, 32 high; None when empty
    x0,y0,x1,y1=c;q=unline(im,c,WIDE) if WIDE else im[y0:y1,x0:x1];
    if q.size<60:return None
    hi=float(np.percentile(q,88));r=int(min(.015*q.size,26));lo=float(np.partition(q.ravel(),r)[r])# a single digit in a wide cell is only a few dark points
    if hi-lo<22:return None
    pale=hi-lo<45
    h,w=q.shape
    def parts(t):
        b=(q<t).astype(np.uint8);k,lab,st,ce=cv2.connectedComponentsWithStats(b,connectivity=8);K=[]
        for i in range(1,k):
            x,y,ww,hh,a=st[i]
            if a<5:continue
            sx,sy=x==0 or x+ww==w,y==0 or y+hh==h
            if sy and hh<.3*h or sx and sy and ww<.14*w and hh>.8*h or ww>.8*w and hh<.25*h or (x<=1 or x+ww>=w-1) and (y<=1 or y+hh>=h-1) and ww<.3*w and (hh<.5*h or ww<4) or sx and (sy or ww<3) and hh>.55*h and ww<.1*w:continue# rests of the lines; a digit may touch the line at its side
            K.append((x,y,x+ww,y+hh,a))
        return K
    def tall(K):# broken print: the parts over one another are one digit
        G=[]
        for z in sorted(K):
            if G and min(G[-1][2],z[2])-max(G[-1][0],z[0])>.45*min(G[-1][2]-G[-1][0],z[2]-z[0]):g=G[-1];G[-1]=(min(g[0],z[0]),min(g[1],z[1]),max(g[2],z[2]),max(g[3],z[3]))
            else:G.append(z[:4])
        return max((g[3]-g[1] for g in G),default=0)
    K=parts(hi-(hi-lo)*.42)
    if h<26 and tall(K)<8 and hi-lo>=45:
        K2=parts(hi-(hi-lo)*.24)
        if tall(K2)>tall(K):K=K2
    if not K:return None
    mh=max(z[3]-z[1] for z in K);
    if pale:# weak print: only when it has the shape of digits, not of specks
        u=[z for z in K if z[3]-z[1]>.6*mh]
        if mh<max(9,.22*h) or len(u)>7 or sum(z[4] for z in u)<.6*sum(z[4] for z in K) or max(z[2]-z[0] for z in u)>2.6*mh:return None
    if max(mh,tall(K))<7:return None
    mh=max(mh,.8*tall(K)) if h<26 else mh
    K=[z for z in K if z[3]-z[1]>.25*mh or z[4]>.08*mh*mh]
    X0,Y0,X1,Y1=min(z[0] for z in K),min(z[1] for z in K),max(z[2] for z in K),max(z[3] for z in K);X0=max(0,X0-1);Y0=max(0,Y0-1);X1=min(w,X1+1);Y1=min(h,Y1+1)
    g=np.clip((q[Y0:Y1,X0:X1].astype(float)-lo)/(hi-lo),0,1);s=24/(Y1-Y0);g=cv2.resize(g,(max(4,round((X1-X0)*s)),24),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR);o=np.ones((32,g.shape[1]+12),np.float32);o[4:28,6:-6]=g;return o
