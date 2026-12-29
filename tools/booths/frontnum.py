# frontnum.py KEY width seat[:file]…: the numbers of the booths where the narrow double column in front ("169|169", running number and booth number) was not read with the table:
# the strip left of the first candidate is cut at its upright lines and read by itself; numbers must rise from row to row
import sys;sys.path[:0]=['work/ocr/lib','work/ocr']
import grid,sheets,net,pymupdf,cv2,pickle,re,json,collections,os,numpy as np,warnings;warnings.filterwarnings('ignore')
from multiprocessing import Pool
S='work/b14/'
def turns(im):return[('r90',cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE)),('r270',cv2.rotate(im,cv2.ROTATE_90_COUNTERCLOCKWISE)),('0',im)] if im.shape[0]>im.shape[1]*1.05 else [('0',im),('180',cv2.rotate(im,cv2.ROTATE_180))]
def page(x):
    f,p,B,W,KW=x;grid.W=W;im0=grid.page(pymupdf.open(f)[p]);best=None
    if KW:sheets.WANT.update(KW)
    for t,i2 in turns(im0):
        for g in(0,13,-2.5):
            grid.GAP=g
            try:x=sheets.cells(i2,keep=True)
            except Exception:x=None
            grid.GAP=0
            if not x:continue
            rows,k,L,bx,im=x;hit=collections.Counter()
            for (y,r),b in zip(rows,bx):
                T=[c[0] for c in r]
                for q in B:
                    if abs(q['y']-y)<14:
                        v=[str(z) for z in q['v'][:4]]
                        for c in range(0,min(6,len(T)-4)):
                            if sum(u==w for u,w in zip(T[c:c+4],v))>=3 and max(q['v'][:4])>9:hit[c]+=1
            if hit and (best is None or hit.most_common(1)[0][1]>best[0]):best=(hit.most_common(1)[0][1],hit.most_common(1)[0][0],bx,im,rows)
            if best and best[0]>=.4*len(B):break
        if best and best[0]>=.4*len(B):break
    if not best:return p,None
    n,c,bx,im,rows=best;XR=float(np.median([r[c][0] for r in bx if len(r)>c]));hh=float(np.median([r[c][3]-r[c][1] for r in bx if len(r)>c]));Y=[b['y'] for b in B];y0,y1=int(min(Y)),int(max(Y)+hh)
    XL=max(0,int(XR-.17*im.shape[1]));bw=grid.ink(im)[y0:y1,XL:int(XR)+3]>0;pr=bw.mean(0);dark=[i for i in range(len(pr)) if pr[i]>.55];ln=[]
    for i in dark:
        if ln and i-ln[-1][-1]<=4:ln[-1].append(i)
        else:ln.append([i])
    ln=[(q[0]+XL,q[-1]+XL) for q in ln]
    if not ln or ln[-1][0]<XR-12:ln.append((int(XR),int(XR)))
    seg=[(a[1]+1,b[0]-1) for a,b in zip(ln,ln[1:]) if b[0]-a[1]>.45*hh];O=[]
    # an upright line the profile did not find: the cell that is much wider than high holds both numbers
    for b in B:
        o=[]
        for u,w in seg[-3:]:
            t=sheets._cut(im,(u,int(b['y']),w,int(b['y']+hh)));o.append(t)
        O.append(o)
    I=[(i,j) for i,r in enumerate(O) for j,q in enumerate(r) if q is not None];T=net.read2([O[i][j] for i,j in I],True) if I else [];R=[['']*len(r) for r in O]
    for (i,j),t in zip(I,T):R[i][j]=t[0]
    return p,(R,[round(s[1]-s[0]) for s in seg[-3:]],round(hh),n)
def cand(r):# the numbers a row may have: the last cell first; six digits are the two numbers side by side
    o=[]
    for s in reversed(r):
        m=re.match(r'^0*(\d{1,3})\s*[ABab]$',s.strip())
        if m:o.append(int(m[1])+.5);continue# 22A stands between 22 and 23
        s=re.sub(r'\D','',s)
        if not s:continue
        if len(s) in(4,6) and s[:len(s)//2]==s[len(s)//2:]:o.append(int(s[len(s)//2:]))
        elif len(s)==6:o+= [int(s[3:]),int(s[:3])]
        elif len(s)==5:o+=[int(s[2:]),int(s[3:])]
        elif len(s)<4:o.append(int(s))
    w={}
    for x in o:w.setdefault(x,1.)
    for s in reversed(r):# the first digit is often lost at the line
        s=re.sub(r'\D','',s)
        if len(s)==2:[w.setdefault(int(s)+100*k,.9) for k in range(1,6)]
        elif len(s)==1:[w.setdefault(int(s)+10*k,.5) for k in range(1,55)]
    return{x:q for x,q in w.items() if 0<x<700}
if __name__=='__main__':
    K,W=sys.argv[1],int(sys.argv[2]);P=pickle.load(open(S+f'par_{K}.pkl','rb'));J=[];who=[]
    for z in sys.argv[3:]:
        a,_,f=z.partition(':');a=int(a);f=f or S+f'f/{K}/{a}.pdf';B=P[a]['B'];pg=collections.OrderedDict()
        for b in B:pg.setdefault(b['p'],[]).append(b)
        for p,L in pg.items():
            if any(b.get('ps') is None for b in L):J.append((f,p,[{k:b[k] for k in('y','v')} for b in L],W,None));who.append((a,p,L))
    with Pool(3) as pl:R=pl.map(page,J,chunksize=1)
    got=collections.defaultdict(dict)
    for (a,p,L),(q,r) in zip(who,R):
        if r:
            for b,c in zip(L,r[0]):got[a][id(b)]=cand(c)
        if '-v' in os.environ.get('V',''):print(a,p,r and (r[1],r[2],r[3],r[0][:6]))
    for a in got:
        B=P[a]['B'];C=[got[a].get(id(b),{}) if b.get('ps') is None else {int(re.match(r'\d+',str(b['ps']))[0]):1.} for b in B];n=len(B)
        # the longest rising chain over the rows; a jump may not be wider than the rows allow by far
        best={};back={}
        for i in range(n):
            for x in C[i]:
                w=C[i][x];s,k=w,None
                for j in range(max(0,i-45),i):
                    for y in C[j]:
                        if (j,y) in best and 0<=x-y<=(i-j)+25 and x-y>=(i-j)*.45 and best[j,y]+w-.004*abs(x-y-(i-j))>s:s,k=best[j,y]+w-.004*abs(x-y-(i-j)),(j,y)
                best[i,x]=s;back[i,x]=k
        if not best:continue
        e=max(best,key=best.get);ch={}
        while e:ch[e[0]]=e[1];e=back[e]
        m=0;last=None
        for i,b in enumerate(B):
            if b.get('ps') is None and i in ch:
                x=ch[i];p=ch.get(i-1);b['ps']=f'{int(x)}A' if x!=int(x) or p==x else int(x);m+=1
        # runs whose length is the gap
        i=0
        while i<n:
            if B[i].get('ps') is None:
                e=i
                while e<n and B[e].get('ps') is None:e+=1
                p=re.match(r'\d+',str(B[i-1]['ps'])) if i else None;q=re.match(r'\d+',str(B[e]['ps'])) if e<n else None
                if p and q and int(q[0])-int(p[0])-1==e-i:
                    for h in range(i,e):B[h]['ps']=int(p[0])+1+h-i;m+=1
                i=e
            i+=1
        print(a,'booths',n,'numbered now',m,'still without',sum(b.get('ps') is None for b in B),'chain',len(ch),'first/last',B[0].get('ps'),B[-1].get('ps'))
    pickle.dump(P,open(S+f'par_{K}.pkl','wb'),4)
