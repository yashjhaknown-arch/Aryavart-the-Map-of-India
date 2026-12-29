# district poverty tables of the NITI Aayog report -> mpi.json {state:[[district,h15,a15,m15,h19,a19,m19]]}
import pymupdf as fitz,re,json,sys
D=fitz.open('work/more/mpi/mpi.pdf');R={};N=re.compile(r'^(\d+\.\d+%?|–|-|—|N/?A)$')
for pn in range(len(D)):
    p=D[pn];w=p.get_text('words');t=p.get_text()
    if not re.search(r'Overview\s+of\s+District',t):continue
    st=re.search(r'([^\n]*?):?\s*Overview\s+of\s+District',t).group(1).strip()
    if st=='Bihar':
        old=[(a[4],a[0],a[1]) for a in D[99].get_text('words')];w=[a for a in w if not any(a[4]==s and abs(a[0]-x)<9 and abs(a[1]-y)<9 for s,x,y in old)]
    rows={}
    for x0,y0,x1,y1,s,*_ in w:rows.setdefault(round((y0+y1)/2/3),[]).append((x0,s))
    L=[]
    for y in sorted(rows):
        r=sorted(rows[y]);L.append((y,r))
    # join neighbours that belong to one line
    M=[];
    for y,r in L:
        if M and y-M[-1][0]<=1:M[-1]=(y,sorted(M[-1][1]+r))
        else:M.append((y,r))
    for y,r in M:
        v=[s for x,s in r if N.match(s)];n=' '.join(s for x,s in r if not N.match(s))
        if len(v)==6:R.setdefault(st,[]).append([n]+v)
        elif len(v)>=3:print('odd',pn+1,st,n,v,file=sys.stderr)
json.dump(R,open('work/more/mpi.json','w'),ensure_ascii=False)
print(sum(map(len,R.values())),{k:len(v) for k,v in R.items()});
