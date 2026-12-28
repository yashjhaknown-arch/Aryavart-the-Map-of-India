# second check of the columns: do the names printed over a column fit the candidate it was given to? hdr.py d1 d2 …
import sys,pickle,re,collections,glob,os
sys.path.insert(0,'work/b14')
import f20b,f20c,mt,numpy as np
from f20 import pages
from rapidfuzz import fuzz
from multiprocessing import Pool
D=mt.D;nz=lambda s:re.sub(r'[^a-z ]',' ',s.lower())
def one(a):
    f,B,k=a
    try:
        ws=next(iter(pages(f)));L=f20b.join(f20b.lines(ws));R=[r for r in B if r['p']==0][:6]
        if not R:return None
        for r in R:
            l=min(L,key=lambda l:abs(l['y']-r['y']));s=len(r['h'])
            if len(l['n'])>=s+k and [x[2] for x in l['n'][s:s+k]]==list(r['v']):break
        else:return None
        c=[((x[0]+x[1])/2) for x in l['n'][s:s+k]];y0=min(r['y'] for r in R)-3;w=[[] for _ in c];gap=np.median(np.diff(c))
        for x0,y,x1,y1,t in ws:
            if y1<y0 and y>y0-170 and re.search('[A-Za-z]{2}',t):
                m=(x0+x1)/2;j=int(np.argmin([abs(m-z) for z in c]))
                if abs(m-c[j])<.62*gap:w[j].append((y,x0,t))
        return [' '.join(t for *_,t in sorted(z)) for z in w]
    except Exception as e:return None
def main(d):
    O=pickle.load(open(D+f'mt_{d}.pkl','rb'));P=pickle.load(open(D+f'par_{d}.pkl','rb'));J=[];K=[]
    for g,x in O.items():
        for a in list(x['S'])[:3]:
            f=D+f'f/{d}/{a}.pdf'
            if not os.path.exists(f):f=next((q for q in glob.glob(D+f'f/{d}/*.pdf') if mt.num(q)==a),None)
            if f:J.append((f,P[a]['B'],P[a]['k']));K.append((g,a))
    with Pool(4) as p:R=p.map(one,J)
    seen=collections.Counter();bad=[]
    for (g,a),h in zip(K,R):
        x=O[g]
        if not h or sum(len(z)>3 for z in h)<.6*len(h):seen['no header']+=1;continue
        N=[nz(c[0]) for c in x['of']];good=wrong=0;w=[]
        for i,j in x['map'].items():
            if i>=len(h) or len(h[i])<4:continue
            q=nz(h[i]);s=[fuzz.token_set_ratio(q,n) for n in N];b=int(np.argmax(s))
            if s[j]>=s[b]-6 and s[j]>=55:good+=1
            elif s[b]>=78 and s[b]-s[j]>18:wrong+=1;w.append((i,h[i][:34],'given',x['of'][j][0],x['of'][j][2],'reads like',x['of'][b][0],x['of'][b][2]))
        seen['checked']+=1;seen['good']+=good;seen['wrong']+=wrong
        if w:bad.append((g,a,w))
    print('==',d,dict(seen))
    for b in bad[:int(os.environ.get('N','14'))]:print('  ',b[0],b[1],b[2][:4])
if __name__=='__main__':
    for d in sys.argv[1:]:main(d)
