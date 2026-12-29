# txtnames.py KEY…: sheets that carry real text: the names printed over the columns against the candidates the columns were given to.
# A pair is shown when the names stand on the sheet in the other order than in the table.
import sys,os,re,pickle,glob,itertools,collections,numpy as np,pymupdf
sys.path.insert(0,'work/b14/')
from rapidfuzz import fuzz
from scipy.optimize import linear_sum_assignment as LSA
pymupdf.TOOLS.mupdf_display_errors(False);S='work/b14/'
nz=lambda s:re.sub('[^a-z ]',' ',s.lower())
def head(f):
    d=pymupdf.open(f)
    for p in range(min(3,len(d))):
        g=d[p]
        W=[(pymupdf.Rect(w[:4])*g.rotation_matrix,w[4]) for w in g.get_text('words')]
        L=[(min(r.x0,r.x1),min(r.y0,r.y1),max(r.x0,r.x1),max(r.y0,r.y1),t) for r,t in W]# word by word: the words of two cells can stand in one line
        N=[((r.x0+r.x1)/2,(r.y0+r.y1)/2) for r,t in W if re.fullmatch(r'\d{1,4}',t)]
        if len(N)<20:continue
        rows={}
        for x,y in N:rows.setdefault(round(y/3),[]).append(x)
        k=max(map(len,rows.values()));full=sorted(y for y,v in rows.items() if len(v)>=k-1)
        if k<5:continue
        y=full[0];X=np.array(sorted(rows[y]));top=y*3-4;C=[[] for _ in X]
        for x0,y0,x1,y1,t in L:
            if y1<top+6 and x1-x0<2.2*np.median(np.diff(X)):C[int(np.abs(X-(x0+x1)/2).argmin())].append((y0 if x1-x0>y1-y0 else x0,t))
        return [' '.join(t for _,t in sorted(c)) for c in C]
    return None
def look(k):
    M=pickle.load(open(S+f'mt_{k}.pkl','rb'));n=bad=0;o=[]
    for a,d in sorted(M.items(),key=lambda t:str(t[0])):
        f=S+f'f/{k}/{a}.pdf'
        if not os.path.exists(f) or not d.get('map'):continue
        try:H=head(f)
        except Exception as e:continue
        if not H:continue
        of=d['of'];m=sorted((c,q) for c,q in d['map'].items() if q<len(of));Q=np.array([[fuzz.token_set_ratio(nz(h),nz(of[q][0])) if len(nz(h).strip())>2 else 0 for h in H] for _,q in m])
        i,j=LSA(-Q);P={m[x][1]:(int(y),Q[x,y]) for x,y in zip(i,j) if Q[x,y]>=78}
        if len(P)<.6*len(m):continue
        n+=1;T=d['T'];O=collections.Counter(P[q][0]-c for c,q in m if q in P);off,cnt=O.most_common(1)[0];own=dict(m);C=[c for c,_ in m]
        if cnt<.6*len(P):# no fixed distance between the headings and the columns: the order alone
            K=[c for c,q in m if q in P];D=dict(zip(sorted((q for c,q in m if q in P),key=lambda q:P[q][0]),K))
        else:D={q:P[q][0]-off for c,q in m if q in P and P[q][0]-off in own}
        ch=[(c,q) for c,q in m if q in D and D[q]!=c]
        if not ch:continue
        # whoever is left without a printed name gets the column that becomes free
        free=[c for c in C if c not in D.values()];rest=[(c,q) for c,q in m if q not in D and c in D.values()]
        if len(free)==len(rest)==1:D[rest[0][1]]=free[0];ch=[(c,q) for c,q in m if q in D and D[q]!=c]
        ok=[abs(T[D[q]]-of[q][2])<=max(40,.12*of[q][2]) for c,q in ch]
        al=[max([fuzz.ratio(nz(of[q][0]),nz(of[r][0])) for _,r in ch if r!=q] or [0]) for c,q in ch]
        o.append((a,'PLAUSIBLE' if all(ok) and sorted(D[q] for _,q in ch)==sorted(c for c,_ in ch) else 'no',max(al)>80,[(of[q][0][:16],of[q][2],int(T[c]),'->',int(T[D[q]]),(c,D[q])) for c,q in ch]))
    return n,o
if __name__=='__main__':
    for k in sys.argv[1:]:
        n,o=look(k);p=[x for x in o if x[1]=='PLAUSIBLE'];print(k,'seats with names',n,'other order',len(o),'plausible',len(p),*[str(x)[:330] for x in p[:40]],*['?? '+str(x)[:200] for x in o if x[1]!='PLAUSIBLE' and not x[2] and max(z[1] for z in x[3])>1500][:12],sep='\n   ')
