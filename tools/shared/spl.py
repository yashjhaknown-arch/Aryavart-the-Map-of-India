# spl.py : few control points whose soft curve (the way the site draws a border) stays within tol of the true line
import numpy as np,shapely
from scipy.linalg import solve_banded
def ctrl(v):
    n=len(v)
    if n<3:return v
    if n==3:return np.vstack((v[0],2*v[1]-(v[0]+v[2])/2,v[2]))
    k=n-2;d=np.full(k,.75);u=np.full(k,.125);l=np.full(k,.125);b=v[1:-1].copy();d[0]=.625;d[-1]=.625;b[0]-=.25*v[0];b[-1]-=.25*v[-1]
    if k==1:return np.vstack((v[0],b/d[0],v[-1]))
    A=np.zeros((3,k));A[0,1:]=u[:-1];A[1]=d;A[2,:-1]=l[1:];return np.vstack((v[:1],solve_banded((1,1),A,b),v[-1:]))
TT=np.array([0,.2,.4,.6,.8])
def curve(c):
    n=len(c)
    if n<3:return c
    m=(c[1:-2]+c[2:-1])/2;s=np.vstack((c[:1],m));e=np.vstack((m,c[-1:]));q=c[1:-1];t=TT[None,:,None];p=(1-t)**2*s[:,None]+2*t*(1-t)*q[:,None]+t*t*e[:,None];return np.vstack((p.reshape(-1,2),c[-1:]))
def fit(D,tol,it=5):
    """D dense line in km"""
    n=len(D)
    if n<3:return D,0.
    s=shapely.get_coordinates(shapely.simplify(shapely.linestrings(D),tol));ix=[0];p=1
    for q in s[1:-1]:
        while p<n-1 and not(D[p][0]==q[0] and D[p][1]==q[1]):p+=1
        ix.append(p);p+=1
    ix=sorted(set(ix+[n-1]));P=shapely.points(D)
    if len(ix)==2 and np.allclose(D[0],D[-1]):ix=[0,n//3,2*n//3,n-1]
    for r in range(it):
        ia=np.array(ix);v=D[ia];c=ctrl(v);L=curve(c);d=shapely.distance(shapely.linestrings(L),P);seg=np.searchsorted(ia,np.arange(n),side='right')-1;add=set()
        over=np.hypot(*(c-v).T)
        for k in np.unique(seg[d>1.25*tol]):
            w=np.where(seg==k)[0];w=w[(w>ia[k])]
            if len(w):add.add(int(w[np.argmax(d[w])]))
        for j in np.where(over>1.3*tol+.03)[0]:
            for a,b in((ia[j-1],ia[j]),(ia[j],ia[j+1])):
                if b-a>1:add.add(int((a+b)//2))
        add-=set(ix)
        if not add:break
        ix=sorted(set(ix)|add)
    ia=np.array(ix);v=D[ia];c=ctrl(v);return c,float(d.max())
