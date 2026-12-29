# Mizoram, Lok Sabha 2009: the archived copy of the sheet holds the first segments only; those with a proven total are taken
import sys,re,collections,numpy as np
sys.path[:0]=['work/ocr/lib','work/b14','work/booth']
import pymupdf,off,cv
pymupdf.TOOLS.mupdf_display_errors(False)
last=0
D=pymupdf.open(cv.B+'b14/f/mz09/2009.pdf');S=collections.defaultdict(list);T={}
for p in D:
    R=[]
    for w in sorted(p.get_text('words'),key=lambda w:(w[1]+w[3])/2):
        y=(w[1]+w[3])/2
        if R and abs(R[-1][0]-y)<4:R[-1][1].append(w)
        else:R.append([y,[w]])
    for y,r in R:
        t=' '.join(w[4] for w in sorted(r));m=re.match(r'(\d+) (\d+)/(\d+) ?-? ?(.*?) (\d+) (\d+) (\d+) (\d+) (\d+)(?: \d+)*$',t)
        if m:
            v=[int(x) for x in m.groups()[4:9]];a=int(m[2])
            if sum(v[:4])==v[4]:S[a].append((int(m[3]),m[4].strip(' -'),v[:4]));last=a
            else:print('sum?',t)
        else:
            m=re.search(r'Station.*? (\d{3,5}) (\d{3,5}) (\d+) (\d+)',t)or re.search(r' (\d+) (\d{4,5}) (\d{4,5}) (\d+) (\d+)$',t)
            if 'olling' in t or 'otal' in t:print(last,t[:120])
C=[c for c in off.GE[(cv.STN['mz'],2009,1,'0')] if c[1]!='NOTA'] if (cv.STN['mz'],2009,1,'0') in off.GE else [];print([c[:3] for c in C])
for a in sorted(S):print(a,len(S[a]),np.array([v for *_,v in S[a]]).sum(0).tolist(),S[a][:2],S[a][-1])
if '-w' in sys.argv:
    k=[3,0,1,2];off_=[C[i] for i in k];tot={1:[88,4948,1855,113],2:[136,4707,2798,155],3:[102,6500,1971,131],4:[62,4035,2391,109]};U={}
    for a,t in tot.items():
        V=np.array([v for *_,v in S[a]]);assert V.sum(0).tolist()==t and [n for n,_,_ in S[a]]==list(range(1,len(V)+1));U[a]=([(c[0],c[1],c[2]) for c in off_],V,[(n,nm) for n,nm,_ in S[a]],0)
    cv.put('mz','2009',U,'c')
