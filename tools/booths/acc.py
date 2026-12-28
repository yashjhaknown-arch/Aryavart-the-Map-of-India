# how far off is a place that is only estimated from the position in the list? tested on UP, whose sheets name the booths
import sys,pickle,json,math,collections,numpy as np
B='work/booth/'
P0=pickle.load(open(B+'../out12/ps.pkl','rb'));XY=pickle.load(open(B+'../out12/ps8.pkl','rb'))[2];LI=collections.defaultdict(list)
for i,(st,ac,part,lo,la,an,bn) in enumerate(P0):
    x,y=XY[i]
    if st=='up' and x==x and y==y and 60<x<100:LI[ac].append((part,x,y))
for Y in('2014','2009'):
    S=pickle.load(open(B+f'raw/up{Y}l.pkl','rb'));D=[]
    for x in S:
        if not x['ac']:continue
        L=sorted(LI[int(x['ac'].split('-')[1])]);n=len(x['b']);nL=len(L)
        if not L:continue
        src=x['s']
        for j in np.where(src==4)[0]:
            k=int(round(np.interp(j,[-1,n],[-1,nL])));k=min(max(k,0),nL-1);a,b=x['x'][j],x['y'][j];c,d=L[k][1],L[k][2]
            D.append(math.hypot((a-c)*math.cos(math.radians(b)),b-d)*111.2)
    D=np.array(D);print(Y,len(D),'median km',round(float(np.median(D)),2),'over 10 km',round(float((D>10).mean()),3),'over 5 km',round(float((D>5).mean()),3),'p75',round(float(np.percentile(D,75)),1))
