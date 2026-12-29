import csv,collections,json,re
B='work/more/';R=csv.reader(open(B+'ib/ni.csv'));h=next(R);next(R);I={k:i for i,k in enumerate(h)}
S=collections.OrderedDict()
for r in R:
    y=int(r[I['SEASON']])
    if y<1990:continue
    S.setdefault(r[0],[]).append(r)
f=lambda r,k:float(r[I[k]]) if r[I[k]].strip() else None
out=[];c=collections.Counter();no=0
for k,L in S.items():
    nd=[f(r,'NEWDELHI_WIND') for r in L];us=[f(r,'USA_WIND') for r in L]
    m=max([x for x in nd if x is not None],default=None);u=max([x for x in us if x is not None],default=None)
    y=int(L[0][I['SEASON']]);n=L[0][I['NAME']];c[y,'nd' if m else 'us']+=1
    out.append((y,n,m,u,len(L),L[0][I['ISO_TIME']],L[0][I['SUBBASIN']],L[0][I['TRACK_TYPE']]))
print(len(out),len([o for o in out if (o[2] or 0)>=34]),'without IMD wind but USA>=34:',[(o[0],o[1],o[3]) for o in out if not o[2] and (o[3] or 0)>=34][:30])
print(sorted((o for o in out if o[2]),key=lambda o:-o[2])[:14]);print([o for o in out if o[0]>=2025]);print(collections.Counter(o[0] for o in out if (o[2] or 0)>=34))
