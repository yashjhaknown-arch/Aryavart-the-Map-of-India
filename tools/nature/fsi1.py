# district-wise forest cover, India State of Forest Report 2023, volume 2 -> fsi.json {state:[[district,area,vdf,mdf,of,total,pct,change,scrub]]}
import pymupdf as fitz,re,json,sys
D=fitz.open('work/more/fsi/v2.pdf');R={};num=re.compile(r'^-?[\d,]+(\.\d+)?$|^-$')
for pn,p in enumerate(D):
    t=p.get_text();ms=list(re.finditer(r'Table\s+[\d.]+\s+District[- ]*wise\s+Forest\s+Cover\s+(?:in|of)\s+([^\n]+)',t,re.I))
    if not ms:continue
    st=re.sub(r'\s+',' ',ms[0].group(1)).strip()
    w=p.get_text('words');hy=[a for a in w if a[4].startswith('District') ];rows={}
    # the table is ended by its total line or the next table
    yc=min((a[1] for i,a in enumerate(w) if re.match(r'District',a[4]) and i>1 and any(b[4].startswith('Forest') for b in w[i+1:i+4]) and any(b[4].startswith('Table') for b in w[max(0,i-3):i])),default=None)
    if yc is None:print('no caption',pn+1,st,file=sys.stderr);continue
    y0=min((a[1] for a in w if a[4]=='Scrub' and a[1]>yc),default=yc+40);nx=[a[1] for a in w if a[4]=='Table' and a[1]>y0+5];y1=min(nx) if nx else 9e9
    W=[a for a in w if y0+4<(a[1]+a[3])/2<y1];L={}
    for a in W:
        if num.match(a[4]):L.setdefault(round((a[1]+a[3])/2),[]).append(a)
    M=[]
    for y in sorted(L):
        if M and y-M[-1][0]<=3:M[-1][1].extend(L[y])
        else:M.append([y,list(L[y])])
    M=[(sum((a[1]+a[3])/2 for a in r)/len(r),sorted(r)) for y,r in M if len(r)>=7]
    if not M:print('no rows',pn+1,st,file=sys.stderr);continue
    zz=sorted(r[-8][0] if len(r)>=8 else r[0][0] for y,r in M);xn=zz[len(zz)//2]-14;M=[(y,[a for a in r if a[0]>=xn]) for y,r in M];M=[(y,r) for y,r in M if len(r)>=7];N={}
    for a in W:
        y=(a[1]+a[3])/2
        if a[0]<xn:
            q=min(range(len(M)),key=lambda q:abs(M[q][0]-y))
            if abs(M[q][0]-y)<16:N.setdefault(q,[]).append((round(y),a[0],a[4]))
    for q,(y,r) in enumerate(M):
        n=' '.join(x[2] for x in sorted(N.get(q,[])));v=[None if a[4]=='-' else float(a[4].replace(',','')) for a in r][:8]
        R.setdefault(st,[]).append([n,pn+1]+v)
json.dump(R,open('work/more/fsi.json','w'),ensure_ascii=False)
for s,L in R.items():print(s,len(L),L[0],[x for x in L if len(x)!=10][:3],L[-1][0])
