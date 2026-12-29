# twopage.py KEY width seat …: tables whose candidates stand on two pages (left half without a total, right half with it): the halves are put together row by row
import sys;sys.path[:0]=['work/ocr/lib','work/ocr']
import sheets,grid,pymupdf,pickle,re,warnings
from multiprocessing import Pool
S='work/b14/';val=sheets.val
def body(R):# rows that hold numbers
    o=[]
    for y,r in R:
        v=[val(t) for t in r]
        if sum(x is not None for x in v)>=.6*len(v):o.append((y,r))
    return o
def page(a):
    f,p,W=a;warnings.filterwarnings('ignore');pymupdf.TOOLS.mupdf_display_errors(False);grid.W=W;im=grid.page(pymupdf.open(f)[p])
    if im is None:return p,None,0
    try:x=sheets.cells(im)
    except Exception:x=None
    if not x:return p,None,0
    R=body(x[0])
    if R and [val(t) for t in R[0][1]][:4] in([1,2,3,4],[2,3,4,5]) or R and [val(t) for t in R[0][1]][-1] is not None and all((val(t) or 0)-(val(q) or 0)==1 for q,t in list(zip(R[0][1],R[0][1][1:]))[2:6]):R=R[1:]# the line that numbers the columns
    return p,R,x[1]
def total(R,k):# the column that carries the total of the valid votes: the largest numbers, before NOTA
    m=[sorted((val(r[c]) or 0) for _,r in R)[len(R)//2] for c in range(k)];b=[c for c in range(k) if c>0 and m[c]>150];return min(b) if b else None
if __name__=='__main__':
    K,W=sys.argv[1],int(sys.argv[2])
    P=pickle.load(open(S+f'par_{K}.pkl','rb'))
    for a in map(int,sys.argv[3:]):
        f=S+f'f/{K}/{a}.pdf';n=len(pymupdf.open(f))
        with Pool(4) as p:G=dict((q,(R,k)) for q,R,k in p.imap_unordered(page,[(f,i,W) for i in range(n)],chunksize=1))
        B=[];bad=[];seq=0;un=0;i=0;K0=None
        while i<n-1:
            L,Q=G[i],G[i+1]
            tl=total(L[0],L[1]) if L[0] else None;j=total(Q[0],Q[1]) if Q[0] else None
            lft=L[0] and Q[0] and len(L[0])>2 and abs(len(L[0])-len(Q[0]))<=2 and j is not None and j<Q[1]-1
            if not lft:un+=1;i+=1;continue
            # the rows of both halves by their number, else by their order
            nl=[val(r[0]) for _,r in L[0]];nr=[val(r[0]) for _,r in Q[0]]
            pr=[(x,y) for x,y in zip(range(len(nl)),range(len(nr)))] if len(nl)==len(nr) else [(x,nr.index(v)) for x,v in enumerate(nl) if v is not None and v in nr]
            for x,y in pr:
                l,r=L[0][x][1],Q[0][y][1];w=[l[0]]+list(l[1:])+list(r[1:]);jj=len(l)-1+j;z=sheets.right(w,1,jj,None);seq+=1
                if z is None or z[1]<1:bad.append((i,L[0][x][0],[l[0][0]],[t[0] for t in w],seq));continue
                B.append(dict(p=i,y=L[0][x][0],h=[l[0][0]],v=z[0],t=z[1],e=[val(t) or 0 for t in w[jj+1:]],fix=z[2],lab='',x0=0,seq=seq,hc=[l[0][1]]))
            i+=2
        kk=max(set(len(b['v']) for b in B),key=[len(b['v']) for b in B].count) if B else 0;B=[b for b in B if len(b['v'])==kk]
        d=dict(B=B,T=[],bad=bad,k=kk,SH=[('scan',kk+2,1,kk+1,None)],pages=n,un=un,fx=sum(b['fix'] for b in B),f=f'{a}.pdf')
        sheets.tail(d);sheets.number(d,a);print(a,'candidates',kk,'booths',len(d['B']),'bad',len(bad),'pages left over',un,'numbers',[b.get('ps') for b in d['B']][:5],[b.get('ps') for b in d['B']][-3:],bad[:1])
        if len(d['B'])>len(P[a]['B'] if a in P else []):P[a]=d
    pickle.dump(P,open(S+f'par_{K}.pkl','wb'),4)
