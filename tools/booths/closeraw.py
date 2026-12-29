# closeraw.py [KEY…]: in the finished booth files, neighbours in the result whose totals are too close for the sums to tell the columns apart
import sys;KS=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,__file__.rsplit('/',1)[0])
import swapraw as W,glob,os,re
if not KS:KS=sorted(os.path.basename(f)[:-5] for f in glob.glob(W.D+'booth/raw/??????*l.pkl') if re.fullmatch(r'[a-z]{2}\d{4}v?l',os.path.basename(f)[:-4]))
for k in KS:
    o=[]
    if k[:2] not in W.STN:continue
    for a,x,L in (W.seats if k[-1]=='v' else W.segs)(k):
        Q=sorted([(c,int(t),q) for c,t,q in L if q],key=lambda z:-z[2])
        if len(Q)<2:continue
        r=sum(z[1] for z in Q)/sum(z[2] for z in Q)
        for i,(p,t,op) in enumerate(Q[:4]):
            for q,u,oq in Q[i+1:5]:
                if oq<.03*Q[0][2] or oq<1500:continue
                now=abs(t-op*r)+abs(u-oq*r);oth=abs(u-op*r)+abs(t-oq*r)
                # how far the two orders differ, set beside the usual scatter of a sheet
                if oth-now<max(60,.012*op):o.append((a,round(r,3),p[:16],op,t,q[:16],oq,u,round(oth-now)))
    if o:print(k,len(o),*o,sep='\n   ')
