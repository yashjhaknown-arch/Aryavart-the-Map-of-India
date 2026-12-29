# typed sheets whose columns go on a second run of pages: the left halves first, then the right halves
import pymupdf,re,pickle,sys,numpy as np
pymupdf.TOOLS.mupdf_display_errors(False);B='work/'
def lines(p):# the words of a page row by row
    w=sorted([tuple(pymupdf.Rect(t[:4])*p.rotation_matrix)+(t[4],) for t in p.get_text('words')],key=lambda t:(t[1]+t[3])/2);R=[]
    for t in w:
        y=(t[1]+t[3])/2
        if R and abs(y-R[-1][0])<4:R[-1][1].append(t)
        else:R.append([y,[t]])
    return [(y,[t[4] for t in sorted(r,key=lambda t:t[0])]) for y,r in R]
num=lambda t:bool(re.fullmatch(r'\d+',t))
def f8():
    d=pymupdf.open(B+'b14/f/ap09/8.pdf');O={}
    for p in range(10):
        a=[(y,r) for y,r in lines(d[p]) if len(r)>=13 and num(r[0]) and num(r[1])];b=[(y,r) for y,r in lines(d[p+10]) if len(r)>=9 and num(r[0]) and '.' in r[1]]
        for y,r in a:
            c=min(b,key=lambda t:abs(t[0]-y),default=None)
            if c is None or abs(c[0]-y)>4:continue
            v=[int(x) for x in r[1:13:2]]+[int(x) for x in c[1][0:6:2]];O[int(r[0])]=(v,int(c[1][6]))
    return O
def f73():
    d=pymupdf.open(B+'b14/f/ap09/73.pdf');O={}
    for p in range(11):
        a=[(y,r) for y,r in lines(d[p]) if len(r)==18 and all(map(num,r))];b=[(y,r) for y,r in lines(d[p+11]) if len(r)==19 and all(map(num,r))]
        for y,r in a:
            c=min(b,key=lambda t:abs(t[0]-y),default=None)
            if c is None or abs(c[0]-y)>4 or r[1:]==[str(i) for i in range(1,18)]:continue
            O[int(r[0])]=([int(x) for x in r[1:]]+[int(x) for x in c[1][:15]],int(c[1][15]))
    return O
if __name__=='__main__':
    V=pickle.load(open(B+'booth/raw/ts2009v.pkl','rb'));print(V[0].keys() if isinstance(V[0],dict) else '',V[0]['n'],str(V[0]['b'][:3])[:200])
    for nm,O in(('8/9',f8()),('73',f73())):
        good=sum(sum(v)==t for v,t in O.values());print(nm,'booths',len(O),'max',max(O),'adding up',good,'votes',sum(t for _,t in O.values()),[(k,sum(v),t) for k,(v,t) in O.items() if sum(v)!=t][:6]);best=[]
        for x in V:
            n=int(x['n'].split('|')[-1]);s={i+1:int(r) for i,r in enumerate(np.asarray(x['v']).sum(1))};c=[k for k in O if k in s];e=[abs(s[k]-O[k][1]) for k in c]
            if c:best.append((round(float(np.median(e)),1),n,x['n'],len(x['b']),len(c)))
        print(sorted(best)[:3])
