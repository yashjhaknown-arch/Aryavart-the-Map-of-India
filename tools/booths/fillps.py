# result sheets printed by the Election Commission's own program: the last line of a page can lose its number under the words "Page 1", and the line for postal votes has none → fillps.py KEY
import sys,pickle,re
S='work/b14/'
def lab(b,p):# the number stands with letters in front of the row: "42A", "11-TOWN DABWALI", or 10 and "A-TOWN DABWALI"
    l=(b.get('lab') or '').strip();h=[x for x in b['h'] if str(x).isdigit()]
    m=re.match(r'(\d{1,3})\s*[-/ ]?\s*\(?([A-Ea-e])\)?(?![A-Za-z])',l) or re.match(r'(\d{1,3})()(?!\d)',l)
    if m and not h:q=int(m[1]);return m[1].lstrip('0')+m[2].upper() if m[2] else q
    m=re.match(r'\(?([A-E])\)?(?![A-Za-z])',l)
    if m and len(h)==1 and int(h[0])>0 and (p is None or str(h[0])==re.sub(r'\D','',str(p))):return str(int(h[0]))+m[1]
def fill(d):
    B=d['B'];o=[];n=[0,0,0]
    for i,b in enumerate(B):# letters first
        if b.get('ps') is None:
            q=lab(b,B[i-1].get('ps') if i else None)
            if q is not None:b['ps']=q;b['h']=b['h'] or [q];n[0]+=1
    for i,b in enumerate(B):
        if b.get('ps') is None and not b['h']:
            p=o[-1].get('ps') if o else 0;q=next((x.get('ps') for x in B[i+1:i+2]),None)
            if i==len(B)-1 and not (b.get('lab') or '').strip() and (b['e'] and b['e'][0]>0 or isinstance(p,int)):
                T=[t for t in d['T']];d['T'].append(b['v']);n[1]+=1;continue
            if isinstance(p,int) and (q==p+2 or q is None and i<len(B)-1):b['ps']=p+1;b['h']=[p+1];n[0]+=1
            else:n[2]+=1
        elif not isinstance(b.get('ps'),int) and not isinstance(b.get('ps'),str) and b['h']:# "Page 2" printed over the number: [52,52,2] or [48,2,48]
            h=[int(x) for x in b['h'] if str(x).isdigit()];g=b.get('p',0)+1;p=next((x['ps'] for x in reversed(o) if isinstance(x.get('ps'),int)),0);q=next((x['ps'] for x in B[i+1:] if isinstance(x.get('ps'),int)),10**6)
            if len(h)>1 and g in h:h.remove(g)
            c=[x for x in h if p<x<q]
            if c:b['ps']=c[-1];n[0]+=1
            else:n[2]+=1
        o.append(b)
    d['B']=o;return n
if __name__=='__main__':
    for k in sys.argv[1:]:
        P=pickle.load(open(S+f'par_{k}.pkl','rb'));N=[0,0,0];w=[]
        for a,d in P.items():
            if not d or not d.get('B'):continue
            n=fill(d);N=[x+y for x,y in zip(N,n)]
            if n[2]:w.append((a,n[2]))
        pickle.dump(P,open(S+f'par_{k}.pkl','wb'),4);print(k,'numbers filled in',N[0],'postal lines taken out',N[1],'still without number',N[2],w[:12])
