# older census totals of the districts, from the same pages -> au/hist.pkl
import pickle,re,collections as C,json,sys
B='./';sys.path.insert(0,B);import pk
T,W=pickle.load(open(B+'au/wg.pkl','rb'));st=pickle.load(open(B+'au/stated.pkl','rb'))
H={}
for d,t in T.items():
    x=W.get(t)
    if not x or not x[1]:continue
    for q in re.findall(r'\{\{\s*(?:Historical populations?|Indian Census|India census population|IN Census Population|Historical population)[^{}]*(?:\{\{[^{}]*\}\}[^{}]*)*\}\}',x[1],re.I|re.S):
        a=re.search(r'\b2001\s*[|=]\s*([\d,]{4,})',q);b=re.search(r'\b2011\s*[|=]\s*([\d,]{4,})',q);c=re.search(r'\b1991\s*[|=]\s*([\d,]{4,})',q)
        if a:H.setdefault(d,[]).append((int(a[1].replace(',','')),int(b[1].replace(',','')) if b else None))
print('with a table',len(H),[ (d,v) for d,v in list(H.items())[:4]])
c=pk.load(B+'au/census.json');I={k:i for i,k in enumerate(c['i'])};V=c['v']
F=pickle.load(open(B+'au/one.pkl','rb'))
bad=[];ok=C.Counter();both=C.Counter()
for d in T:
    i=I['d-'+d];p,p0,p1=V['p'][i],V['p0'][i],V['p1'][i];o=100*(p1/p0-1) if p0 else None;h=H.get(d);g=st.get(d)
    hg=[100*(p/a-1) for a,_ in h] if h else []
    k=(('o' if o is not None else '-')+('h' if h else '-')+('g' if g else '-'));both[k]+=1
    if h and g:ok['table = stated' if min(abs(x-y) for x in hg for y in g)<=.35 else 'table <> stated']+=1
    if h and o is not None:ok['table = ours' if min(abs(x-o) for x in hg)<=.35 else 'table <> ours']+=1
    if g and o is not None:ok['stated = ours' if min(abs(o-y) for y in g)<=.35 else 'stated <> ours']+=1
    if o is not None and (h or g) and min([abs(o-y) for y in (g or [])]+[abs(o-x) for x in hg])>.35:bad.append((d,round(o,2),g,[round(x,2) for x in hg]))
print(both);print(ok);print(len(bad))
for b in bad:print(*b)
pickle.dump(H,open(B+'au/hist.pkl','wb'))
